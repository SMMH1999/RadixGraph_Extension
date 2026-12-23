#include "../../src/radixgraph.h"
#include <sys/resource.h>
#include <numeric>
#include <string>
#include <iostream>

using Timer = std::chrono::steady_clock;
using namespace std::chrono;
static void check(bool ok) {
    if (!ok) {
        std::cerr << "Reference or operation check failed\n";
        std::exit(2);
    }
}

int main(int argc, char** argv) {
    if (argc != 7) return 1;
    const int d = std::stoi(argv[1]), seed = std::stoi(argv[2]);
    const std::string load = argv[3], mode = argv[4], pass = argv[6];
    const int w = std::stoi(argv[5]);
    check((d == 1024 || d == 4096) && (w == 32 || w == 64 || w == 128 || w == 256 || w == 512));
    check(pass == "verify" || pass == "time" || pass == "profile");
    check(load=="hot" || load=="wide" || load=="phase" || load=="sparse_reads" || load=="cycle" || load=="toggle");
    const bool verify = pass != "time";
    const NodeID root = 0;
    RadixGraph graph(d+1, d==1024 ? 11 : 13, 1, 8192);
    for (int j=1; j<=d; ++j) check(graph.InsertEdge(root,j,1));
    graph.CreateSnapshots();
    auto& p = graph.repeat;
    p.window = w;
    p.instrument = verify;
    if (mode=="adaptive") p.mode = RepeatPolicy::Adaptive;
    else if (mode=="fixed") p.mode = RepeatPolicy::Fixed;
    else if (mode=="rate") p.mode = RepeatPolicy::Rate;
    else if (mode=="short") graph.SetExpandRate(1.25);
    else if (mode=="detect") p.mode = RepeatPolicy::Detect;
    else check(mode=="base" || mode=="control");

    std::mt19937 rng(seed);
    std::vector<int> order(d);
    std::iota(order.begin(),order.end(),1);
    std::shuffle(order.begin(),order.end(),rng);
    struct Change { int key, kind; float value; };
    std::vector<Change> trace;
    for (int i=0; i<4*d; ++i) {
        bool hot = load=="hot" || load=="sparse_reads" || (load=="phase" && (i<d || i>=3*d));
        int key = 1 + int(rng() % (hot ? d/64 : d));
        int kind = 0;
        if (load=="cycle") {
            key = order[i%d];
            kind = (i/d)%2 ? 1 : -1;
        } else if (load=="toggle") {
            key = 1 + (i/128)%8;
            if (i%128==63) kind = -1;
            if (i%128==64) kind = 1;
        }
        trace.push_back({key,kind,kind<0 ? 0.f : float(i+2)});
    }
    std::vector<float> truth(d+1,1), seen(d+1);
    truth[0]=0;
    std::vector<WeightedEdge> out;
    out.reserve(d);
    std::vector<long long> reads;
    long long writes=0;
    auto read = [&] {
        out.clear();
        auto start=Timer::now();
        bool ok=graph.GetNeighbours(root,out);
        auto ns=duration_cast<nanoseconds>(Timer::now()-start).count();
        check(ok);
        reads.push_back(ns);
        if (!verify) return;
        std::fill(seen.begin(),seen.end(),0);
        for (auto& edge: out) {
            auto k=graph.GetExternalID(edge);
            check(k>0 && k<=NodeID(d) && seen[k]==0 && edge.weight!=0);
            seen[k]=edge.weight;
        }
        check(seen==truth);
    };
    for (int i=0;i<4*d;i+=16) {
        auto start=Timer::now();
        for (int j=i;j<i+16;++j) {
            const auto& c=trace[j];
            bool ok = c.kind<0 ? graph.DeleteEdge(root,c.key) :
                      c.kind>0 ? graph.InsertEdge(root,c.key,c.value) :
                                 graph.UpdateEdge(root,c.key,c.value);
            check(ok);
        }
        writes+=duration_cast<nanoseconds>(Timer::now()-start).count();
        if (verify) for (int j=i;j<i+16;++j) truth[trace[j].key]=trace[j].value;
        if (load=="sparse_reads" && (i+16)%512!=0) continue;
        read();
    }
    if (verify) {
        if (mode=="adaptive" && load=="hot") check(p.folds>0);
        if (mode=="adaptive" && load=="toggle" && w==64) check(p.folds>0);
        if (mode=="adaptive" && load=="wide") check(p.folds==0);
        std::cout << p.folds << ',' << p.removed << ',' << p.merges << ','
                  << p.outputs*sizeof(WeightedEdge) << ',' << p.scanned;
        if (pass=="profile") std::cout << "," << p.detection_ns << "," << p.guard_ns << "," << p.packing_ns << "," << p.merge_ns;
        graph.CreateSnapshots();
        read();
    } else {
        std::sort(reads.begin(),reads.end());
        struct rusage usage{};
        check(getrusage(RUSAGE_SELF,&usage)==0 && writes>0);
        std::cout << reads[(99*reads.size()+99)/100-1] << ','
                  << (4.0*d*1e9/writes) << ',' << usage.ru_maxrss;
    }
}
