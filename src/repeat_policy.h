#pragma once
#include <algorithm>
#include <cstdint>
#include <cstdlib>
#include "utils.h"

// Experimental build only. One caller, latest-state queries, valid edge operations.
struct RepeatPolicy {
    enum Mode { Base, Fixed, Rate, Adaptive, Detect, Early, Fused, Combined, Reverse };
    Mode mode = Base;
    std::uint64_t exits=0, reuses=0;
    int window = 64;
    bool instrument = false;
    using Clock = std::chrono::steady_clock;
    std::uint64_t detection_ns=0, guard_ns=0, packing_ns=0, merge_ns=0;
    Clock::time_point tick() const { return instrument ? Clock::now() : Clock::time_point{}; }
    void finish(Clock::time_point start, std::uint64_t& total) {
        if (instrument) total += std::chrono::duration_cast<std::chrono::nanoseconds>(Clock::now()-start).count();
    }
    std::uint64_t folds = 0, removed = 0, merges = 0, outputs = 0, scanned = 0;
    void read(WeightedEdgeArray& a, int timestamp) {
        if (instrument) scanned += a.physical_size.load();
        if (mode == Base) return;
        if (timestamp != 2147483647 || global_info.is_mixed_workloads || a.timestamp)
            std::abort();
        a.read_in_window = true;
    }

    void append(WeightedEdgeArray& a, int threads, SegmentedBitmap& bits) {
        if (mode == Base) return;
        if (threads != 1 || global_info.is_mixed_workloads || a.timestamp ||
            (window < 32 || window > 512 || (window & (window - 1)))) std::abort();
        if (++a.pending_changes < window) return;
        a.pending_changes = 0;
        const int end = a.physical_size.load(), base = a.snapshot_deg.load();
        const bool read = a.read_in_window;
        a.read_in_window = false;
        auto* e = a.edge;
        auto distinct = [&](int start) {
            int unique = 0;
            for (int i = start; i < end; ++i) {
                if (!bits.get_bit(e[i].idx)) {
                    bits.set_bit(e[i].idx);
                    ++unique;
                }
            }
            for (int i = start; i < end; ++i) bits.clear_bit(e[i].idx);
            return unique;
        };
        int cached = -1;
        if (mode == Reverse || mode == Early || mode == Fused || mode == Combined) {
            const bool early = mode == Early || mode == Combined;
            const bool fuse = mode == Fused || mode == Combined;
            int first = end, unique = 0;
            auto extend = [&](int lower, bool cutoff) {
                while (first > lower) {
                    const int key = e[--first].idx;
                    if (!bits.get_bit(key)) {
                        bits.set_bit(key);
                        ++unique;
                        // Both thresholds are now decided, including hysteresis.
                        if (cutoff && 4 * unique > 3 * window) break;
                    }
                }
            };
            extend(end - window, early);
            if (instrument && first > end-window) ++exits;
            if (2 * unique <= window && read) a.fold_enabled = true;
            a.cold_windows = 4 * unique > 3 * window ? std::min(2, a.cold_windows+1) : 0;
            if (a.cold_windows == 2) a.fold_enabled = false;
            const bool candidate = read && a.fold_enabled && end-base <= 4*window;
            if (candidate && fuse) {
                // Resume even an interrupted suffix before using the exact count.
                extend(base, false);
                cached = unique;
                if (instrument) ++reuses;
            }
            for (int i=first; i<end; ++i) bits.clear_bit(e[i].idx);
            if (!candidate) return;
        }
        if (mode == Adaptive || mode == Detect) {
            auto begin = tick();
            const int repeats = window - distinct(end - window);
            if (2 * repeats >= window && read) a.fold_enabled = true;
            a.cold_windows = 4 * repeats < window ? std::min(2, a.cold_windows + 1) : 0;
            if (a.cold_windows == 2) a.fold_enabled = false;
            finish(begin, detection_ns);
            if (mode == Detect || !a.fold_enabled) return;
        }
        if (mode != Fixed && !read) return;
        // Bound work per closed window and keep the summary inside the log.
        if (end - base > 4 * window) return;
        auto guard_start = tick();
        const int keep = cached >= 0 ? cached : distinct(base);
        finish(guard_start, guard_ns);
        if (keep == end - base || keep > (a.cap.load() - base) / 4) return;

        // Pack winners right-to-left, retaining tombstones and winner order.
        auto pack_start = tick();
        int dst = end;
        for (int i = end - 1; i >= base; --i) {
            const auto item = e[i];
            if (bits.get_bit(item.idx)) continue;
            bits.set_bit(item.idx);
            e[--dst] = item;
        }
        for (int i = dst; i < end; ++i) bits.clear_bit(e[i].idx);
        std::move(e + dst, e + end, e + base);
        a.size.store(base + keep);
        a.physical_size.store(base + keep);
        finish(pack_start, packing_ns);
        if (instrument) {
            ++folds;
            removed += end - base - keep;
        }
    }
};
