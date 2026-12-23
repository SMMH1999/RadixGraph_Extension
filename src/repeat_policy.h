#pragma once
#include <algorithm>
#include <cstdint>
#include <cstdlib>
#include "utils.h"

// Experimental build only. One caller, latest-state queries, valid edge operations.
struct RepeatPolicy {
    enum Mode { Base, Fixed, Rate, Adaptive };
    Mode mode = Base;
    int window = 64;
    bool instrument = false;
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
            (window != 64 && window != 256)) std::abort();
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
        if (mode == Adaptive) {
            const int repeats = window - distinct(end - window);
            if (2 * repeats >= window && read) a.fold_enabled = true;
            a.cold_windows = 4 * repeats < window ? std::min(2, a.cold_windows + 1) : 0;
            if (a.cold_windows == 2) a.fold_enabled = false;
            if (!a.fold_enabled) return;
        }
        if (mode != Fixed && !read) return;
        // Bound work per closed window and keep the summary inside the log.
        if (end - base > 4 * window) return;
        const int keep = distinct(base);
        if (keep == end - base || keep > (a.cap.load() - base) / 4) return;

        // Pack winners right-to-left, retaining tombstones and winner order.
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
        if (instrument) {
            ++folds;
            removed += end - base - keep;
        }
    }
};
