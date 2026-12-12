// C++17. Run from a checkout containing q2_reliability_inputs.csv or data/q2_reliability_inputs.csv.
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string>
#include <tuple>
#include <vector>

constexpr int ports = 3, sites = 10, groups = ports + sites;
constexpr int deadline = 600, horizon = 3600;
constexpr int rocketPayload = 125, harbourAnnualSlots = 1432;
constexpr double mass = 100000000, harbourMonthlyLift = 179000.0 / 12;
constexpr double liftTarget = 26760250.0 / ports, groundTarget = 73239750;
constexpr double eps = 1e-5;
constexpr std::array<int,12> monthDays{31,28,31,30,31,30,31,31,30,31,30,31};
constexpr std::array<int,sites> earthAnnualSlots{54,3519,271,5900,162,487,379,379,704,920};
constexpr std::array<bool,sites> openSites{false,true,false,true,false,true,true,false,true,true};
constexpr uint64_t step = 0x9e3779b97f4a7c15ULL;
constexpr double anchorFee = 52500000, groundFee = 150000000, liftFee = 60000;
constexpr double siteFee = 200000000, siteMonthFee = 5000000.0 / 12;

// Baseline rows come from the pinned Q1 transport data/solution. The CSV supplies
// the Q2 failure probability, grounding duration, and concentrated stress window.
struct Inputs { double failure = -1; int grounding = -1, stressStart = -1, stressDays = -1; };
std::vector<std::string> cells(const std::string& s) {
    std::vector<std::string> fields(1);
    bool quoted = false;
    for (size_t i = 0; i < s.size(); ++i) {
        const char ch = s[i];
        if (ch == '"' && quoted && i+1 < s.size() && s[i+1] == '"') {
            fields.back() += ch;
            ++i;
        } else if (ch == '"') {
            quoted = !quoted;
        } else if (ch == ',' && !quoted) {
            fields.emplace_back();
        } else if (ch != '\r') {
            fields.back() += ch;
        }
    }
    return fields;
}
Inputs load(const char* path) {
    std::ifstream stream(path);
    if (!stream) throw std::runtime_error("Cannot open Q2 inputs");
    Inputs cfg;
    std::string line;
    std::getline(stream, line);
    while (std::getline(stream, line)) {
        const auto r = cells(line);
        if (r.size() <= 18) continue;
        if (r[1] == "GROUND" && r[5] == "low") {
            if (r[3] == "cargo_failure_probability_per_attempt") cfg.failure = std::stod(r[6]);
            if (r[3] == "post_failure_suspension_sensitivity") cfg.grounding = std::stoi(r[6]);
        }
        if (r[1] == "LIFT_H1" && r[5] == "lift_medium_continuous") {
            cfg.stressStart = std::stoi(r[17]) - 1;
            cfg.stressDays = std::stoi(r[18]);
        }
    }
    if (!(cfg.failure >= 0 && cfg.failure < 1) || cfg.grounding < 0 || cfg.stressStart < 0
        || cfg.stressDays <= 0 || cfg.stressStart + 3*cfg.stressDays > 365)
        throw std::runtime_error("Q2 input rows are missing or invalid");
    return cfg;
}

uint64_t mix(uint64_t z) {
    z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
    z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
    return z ^ (z >> 31);
}
double unit(uint64_t raw) { return ((raw >> 11) + 0.5) * 0x1p-53; }
uint64_t pathKey(int id) { return mix(20261203ULL + step * id); }
int quota(int annual, int t) { return annual * (t+1) / 12 - annual * t / 12; }
int flights(double q) { return int(std::ceil(std::max(0.0, q-eps) / rocketPayload)); }

int laneQuota(int t, bool split, int lane) {
    const int all = quota(harbourAnnualSlots,t);
    if (!split) return all;
    const int previous = harbourAnnualSlots * t / 12;
    const int lane0 = (previous+all)/2 - previous/2;
    return lane == 0 ? lane0 : all-lane0;
}

using GroundBooking = std::array<int,sites>;
using AnchorBooking = std::array<double,2>;
struct Plan {
    bool split;
    std::vector<GroundBooking> ground;
    std::vector<AnchorBooking> anchor;
};
Plan build(bool split) {
    Plan plan{split, std::vector<GroundBooking>(deadline-1), std::vector<AnchorBooking>(deadline-1)};
    std::vector<std::tuple<int,int,int>> busy;
    for (int t = 0; t < deadline-1; ++t)
        for (int j = 0; j < sites; ++j)
            if (openSites[j]) busy.emplace_back(-quota(earthAnnualSlots[j],t), t, j);
    std::sort(busy.begin(),busy.end());
    int remaining = flights(groundTarget);
    for (auto [minus,t,j] : busy) {
        if (!remaining) break;
        const int n = std::min(remaining,-minus);
        plan.ground[t][j] = n;
        remaining -= n;
    }
    assert(!remaining);
    const int lanes = split ? 2 : 1;
    for (int c = 0; c < lanes; ++c) {
        const double target = liftTarget / lanes, monthly = harbourMonthlyLift / lanes;
        double ready = 0, maximum = 0;
        for (int t = 1; t < deadline-1; ++t) {
            ready += monthly;
            const double ship = std::min(ready, double(laneQuota(t,split,c) * rocketPayload));
            maximum += ship;
            ready -= ship;
        }
        double upstream = std::min(target,maximum);
        std::vector<int> book(deadline-1);
        int n = flights(upstream);
        for (int t = deadline-2; t >= 1; --t) {
            book[t] = std::min(n,laneQuota(t,split,c));
            n -= book[t];
        }
        assert(n==0);
        ready = 0;
        for (int t = 1; t < deadline-1; ++t) {
            const double incoming = std::min(upstream,monthly);
            upstream -= incoming;
            ready += incoming;
            plan.anchor[t][c] = std::min(ready,double(book[t]*rocketPayload));
            ready -= plan.anchor[t][c];
        }
        assert(std::abs(upstream + ready) < eps);
    }
    return plan;
}

enum class Pattern { None, Harbour, Alternating, Single, Synchronized, Independent };
struct Scenario {
    std::string name;
    Pattern pattern = Pattern::None;
    bool sway = true, mechanical = true;
    double swayCapacity = 0.7, failure = 0;
    int grounding = 0;
    bool fleetWide = false;
    bool focalAnchorClosure = false;
};
struct Tether {
    enum State { Nominal, Sway, Down } state = Nominal;
    uint64_t rng;
    double draw(const Scenario& s) {
        const double available = state == Nominal ? 1.0 : state == Sway ? s.swayCapacity : 0.0;
        rng += step;
        const double u = unit(mix(rng));
        if (state == Nominal) {
            if (s.mechanical && u < 0.004) state = Down;
            else if (s.sway && u >= 0.004 && u < 0.016) state = Sway;
        } else if (state == Sway && u < 0.25) {
            state = Nominal;
        } else if (state == Down && u < 1.0/6) {
            state = Nominal;
        }
        return available;
    }
};
using Factors = std::array<std::array<double,2>,ports>;
struct LiftYears {
    std::array<Tether,2*ports> tether;
    std::array<Factors,12> months;
    uint64_t seed;
    explicit LiftYears(uint64_t key):seed(key) {
        for (int i=0; i<2*ports; ++i) tether[i].rng=mix(seed ^ (0xc0325791f521a9f3ULL * (i+1)));
    }
    void prepare(int year,const Scenario& scenario,const Inputs& cfg) {
        if (scenario.pattern==Pattern::None || (year && scenario.pattern<=Pattern::Single)) {
            for (auto& month : months) for (auto& pair : month) pair.fill(1.0);
            return;
        }
        for (auto& month : months) month = {};
        for (int day=0;day<365;++day) {
            const int begin=12*day, end=begin+12;
            const int m0=begin/365, m1=(end-1)/365;
            for (int h=0;h<ports;++h) for (int c=0;c<2;++c) {
                double rate=1.0;
                if (scenario.pattern==Pattern::Independent || scenario.pattern==Pattern::Synchronized) {
                    if (c && scenario.pattern==Pattern::Synchronized) continue;
                    rate=tether[2*h+c].draw(scenario);
                } else if (h==0) {
                    const int offset=(c && scenario.pattern==Pattern::Alternating)?2*cfg.stressDays:0;
                    const int start=cfg.stressStart+offset;
                    if (day>=start && day<start+cfg.stressDays &&
                        !(c && scenario.pattern==Pattern::Single)) rate=0;
                }
                const int first=std::min(end,365*(m0+1))-begin;
                months[m0][h][c]+=rate*first/365;
                if(m0!=m1) months[m1][h][c]+=rate*(12-first)/365;
            }
        }
        if (scenario.pattern==Pattern::Synchronized)
            for (auto& month : months)
                for (auto& pair : month) pair[1] = pair[0];
    }
};

struct Dispatch {
    int nominal=0, stride=1, first=1, last=0, tried=0;
    size_t next=0;
    double stock=0, good=0, loss=0;
    std::array<int,512> failures{};
    size_t count=0;
    void findFailures(double p,uint64_t seed) {
        if (!p || !last) return;
        const double log1mp=std::log1p(-p);
        int pos=0;
        while (true) {
            seed += step;
            const double gap=1+std::floor(std::log(unit(mix(seed)))/log1mp);
            if (gap>nominal-pos) break;
            pos += int(gap);
            assert(count<failures.size());
            failures[count++]=pos;
        }
    }
    bool run(int lo,int hi,double& request) {
        if (!last || stock<eps || request<eps || hi<first || lo>last) return false;
        lo=std::max(lo,first);hi=std::min(hi,last);
        if ((lo-first)%stride) ++lo;
        bool incident=false;
        while (lo<=hi && stock>eps && request>eps) {
            while (next<count && (failures[next]<lo || (failures[next]-first)%stride)) ++next;
            const int failed=next<count?failures[next]:nominal+1;
            const int end = std::min(hi,failed-1);
            if (end>=lo) {
                const int use=std::min(1+(end-lo)/stride,flights(std::min(stock,request)));
                const double payload=std::min({stock,request,double(use*rocketPayload)});
                tried+=use;
                stock-=payload;
                request-=payload;
                good+=payload;
                lo+=stride*use;
            } else {
                const double payload=std::min({stock,request,double(rocketPayload)});
                stock-=payload;
                loss+=payload;
                ++tried;
                ++next;
                lo+=stride;
                incident=true;
            }
        }
        return incident;
    }
};
struct Closure {
    int after=-1, before=-1;
    bool blocked(int day) const { return day>=after && day<before; }
    void close(int day,int n) { if (n) {after=day+1;before=day+n+1;} }
};
struct Outcome {
    int finish=0, anchorTries=0, groundTries=0, siteMonths=0;
    double cost=0, stockPeak=0, focalStock=0, anchorLanePeak=0, loss=0, q600=0;
    std::array<double,12> firstYear{};
};

Outcome simulate(const Plan& plan,const Scenario& scenario,const Inputs& cfg,uint64_t seed) {
    const int lanes=plan.split?2:1;
    std::array<AnchorBooking,ports> committed{}, inventory{}, liftFlight{};
    std::array<Closure,groups> siteClose{};
    Closure anchorFleet,groundFleet;
    LiftYears rates(seed);
    std::array<bool,sites> used{};
    Outcome out;
    double moon=0,arrival=0,committedR=0,lifted=0,cumulativeGroundLoss=0;
    int day0=0;
    for (int t=0;t<horizon;++t) {
        const int days=monthDays[t%12];
        moon+=arrival;
        if (t<12) out.firstYear[t]=arrival;
        if (t==deadline-1) out.q600=moon;
        if (moon>=mass-eps) {
            assert(std::abs(moon-mass)<eps);
            out.finish=t+1;
            if (t<deadline) out.q600=mass;
            break;
        }
        arrival=0;
        if(t%12==0) rates.prepare(t/12,scenario,cfg);
        std::array<std::array<Dispatch,2>,ports> ad{};
        std::array<AnchorBooking,ports> ask{};
        for (int h=0;h<ports;++h) {
            for (int c=0;c<lanes;++c) {
                inventory[h][c]+=liftFlight[h][c];
                out.anchorLanePeak=std::max(out.anchorLanePeak,t<12?inventory[h][c]:0);
                ask[h][c]=liftTarget/lanes-committed[h][c];
                Dispatch& a=ad[h][c];
                a.nominal=quota(harbourAnnualSlots,t);
                a.stride=lanes;
                if(plan.split) {
                    const bool odd=(harbourAnnualSlots*t/12)%2;
                    a.first=(c==0)==odd?1:2;
                }
                int n=laneQuota(t,plan.split,c);
                double loadable=inventory[h][c];
                if (t<deadline-1) {
                    const double planned=plan.anchor[t][c];
                    n=flights(planned);
                    if (ask[h][c]>loadable+eps)
                        loadable=std::min(loadable,std::max(planned,std::floor((loadable+eps)/rocketPayload)*rocketPayload));
                } else if (ask[h][c]>loadable+eps) {
                    loadable=std::floor((loadable+eps)/rocketPayload)*rocketPayload;
                }
                a.last=n?a.first+a.stride*(n-1):0;
                a.stock=loadable;
                a.findFailures(scenario.failure,mix(seed ^ (0x4ab17ULL*(t+1)) ^ (0x12ae879ULL*(h+1))));
            }
            const double portInventory=inventory[h][0]+inventory[h][1];
            if (t<12) {
                out.stockPeak=std::max(out.stockPeak,portInventory);
                if (h==0) out.focalStock=std::max(out.focalStock,portInventory);
            }
        }
        auto fireAnchors=[&](int h,int d) {
            Closure& close=scenario.fleetWide?anchorFleet:siteClose[h];
            const int day=day0+d;
            if (close.blocked(day)) return;
            if (scenario.focalAnchorClosure && h==0 && day>=cfg.stressStart+cfg.stressDays
                && day<cfg.stressStart+2*cfg.stressDays) return;
            bool incident=false;
            for (int c=0;c<lanes;++c) {
                auto& a=ad[h][c];
                const int lo=a.nominal*d/days+1, hi=a.nominal*(d+1)/days;
                incident |= a.run(lo,hi,ask[h][c]);
            }
            if(incident) close.close(day,scenario.grounding);
        };
        if(!scenario.fleetWide)
            for(int h=0;h<ports;++h) for(int d=0;d<days;++d) fireAnchors(h,d);
        else
            for(int d=0;d<days;++d) for(int h=0;h<ports;++h) fireAnchors(h,d);
        for (int h=0;h<ports;++h) for(int c=0;c<lanes;++c) {
            auto& a=ad[h][c];
            inventory[h][c]-=a.good+a.loss;
            if (std::abs(inventory[h][c])<eps) inventory[h][c]=0;
            assert(inventory[h][c]>=0);
            committed[h][c]+=a.good;
            arrival+=a.good;
            out.loss+=a.loss;
            out.anchorTries+=a.tried;
            const auto avail = rates.months[t%12][h];
            const double liftCap=harbourMonthlyLift*(plan.split ? avail[c]/2:(avail[0]+avail[1])/2);
            const double room=liftTarget/lanes-committed[h][c]-inventory[h][c];
            liftFlight[h][c]=std::max(0.0,std::min(room,liftCap));
            lifted+=liftFlight[h][c];
        }
        std::array<Dispatch,sites> gd{};
        for(int j=0;j<sites;++j) if(openSites[j]) {
            auto& a=gd[j];
            a.nominal=quota(earthAnnualSlots[j],t);
            a.last=t<deadline-1?plan.ground[t][j]:a.nominal;
            a.stock=mass+a.nominal*rocketPayload;
            a.findFailures(scenario.failure,mix(seed ^ (0x4ab17ULL*(t+1)) ^ (0x12ae879ULL*(j+ports+1))));
        }
        double request=groundTarget-committedR;
        auto fireGround=[&](int j,int d) {
            auto& a=gd[j];
            if(!a.last) return;
            Closure& close=scenario.fleetWide?groundFleet:siteClose[j+ports];
            if(close.blocked(day0+d)) return;
            const int lo=a.nominal*d/days+1, hi=a.nominal*(d+1)/days;
            if(a.run(lo,hi,request)) close.close(day0+d,scenario.grounding);
        };
        if(!scenario.fleetWide)
            for(int j=0;j<sites;++j) for(int d=0;d<days;++d) fireGround(j,d);
        else
            for(int d=0;d<days;++d) for(int j=0;j<sites;++j) fireGround(j,d);
        double groundLoss=0;
        for(int j=0;j<sites;++j) {
            const auto& a=gd[j];
            committedR+=a.good;
            arrival+=a.good;
            out.groundTries+=a.tried;
            groundLoss+=a.loss;
            if(a.tried) {used[j]=true;++out.siteMonths;}
        }
        out.loss+=groundLoss;
        double stored=0;
        for(int h=0;h<ports;++h)
            for(int c=0;c<lanes;++c) stored+=inventory[h][c]+liftFlight[h][c];
        cumulativeGroundLoss+=groundLoss;
        const double groundSent=committedR+cumulativeGroundLoss;
        assert(std::abs(lifted+groundSent-moon-arrival-stored-out.loss)<1e-3);
        day0+=days;
    }
    out.cost=(lifted*liftFee+out.anchorTries*anchorFee+out.groundTries*groundFee
              +std::count(used.begin(),used.end(),true)*siteFee+out.siteMonths*siteMonthFee)/1e12;
    return out;
}

double gap(const Outcome& baseline,const Outcome& outcome) {
    double peak=0;
    for(size_t t=0;t<baseline.firstYear.size();++t)
        peak=std::max(peak,baseline.firstYear[t]-outcome.firstYear[t]);
    return peak;
}
int main(int argc,char** argv) {
    const char* path=argc>1?argv[1]:"q2_reliability_inputs.csv";
    const Inputs cfg=load(path);
    const Plan pooled=build(false),dual=build(true);
    const Outcome pooled0=simulate(pooled,{},cfg,1),dual0=simulate(dual,{},cfg,1);
    assert(pooled0.finish==600 && pooled0.anchorTries==214083 && pooled0.groundTries==585918);
    assert(std::abs(pooled0.cost-100.735255833333)<1e-9);
    assert(dual0.groundTries==585918);
    std::cout<<std::fixed<<std::setprecision(8);
    auto det=[&](const Scenario& s,bool split,const Outcome& control) {
        const auto o=simulate(split?dual:pooled,s,cfg,1);
        std::cout<<"DET,"<<s.name<<","<<o.finish<<","<<o.cost<<","<<gap(control,o)<<","
                 <<o.focalStock<<","<<o.stockPeak<<","<<o.anchorLanePeak<<","<<o.q600
                 <<","<<o.anchorTries<<","<<o.groundTries<<"\n";
    };
    det({"pooled-control"},false,pooled0);
    det({"dual-control"},true,dual0);
    det({"pooled-harbour",Pattern::Harbour},false,pooled0);
    det({"dual-synchronized",Pattern::Harbour},true,dual0);
    det({"dual-alternating",Pattern::Alternating},true,dual0);
    det({"dual-single",Pattern::Single},true,dual0);
    det({"pooled-harbour-plus-anchor",Pattern::Harbour,true,true,0.7,0,0,false,true},false,pooled0);
    det({"dual-alternating-plus-anchor",Pattern::Alternating,true,true,0.7,0,0,false,true},true,dual0);
    if(argc>2 && std::string(argv[2])=="det") return 0;
    struct Case { Scenario sc; bool split; };
    const double p=cfg.failure;
    const int d=cfg.grounding;
    const std::vector<Case> cases{
        {{"pooled-rocket-only",Pattern::None,true,true,0.7,p,d,false},false},
        {{"dual-rocket-only",Pattern::None,true,true,0.7,p,d,false},true},
        {{"pooled-synchronized",Pattern::Synchronized,true,true,0.7,p,d,false},false},
        {{"dual-synchronized",Pattern::Synchronized,true,true,0.7,p,d,false},true},
        {{"dual-independent",Pattern::Independent,true,true,0.7,p,d,false},true},
        {{"dual-sway-only",Pattern::Independent,true,false,0.7,p,d,false},true},
        {{"dual-mechanical-only",Pattern::Independent,false,true,0.7,p,d,false},true},
        {{"dual-independent-60",Pattern::Independent,true,true,0.6,p,d,false},true},
        {{"dual-independent-80",Pattern::Independent,true,true,0.8,p,d,false},true},
        {{"dual-fleet-wide",Pattern::Independent,true,true,0.7,p,d,true},true},
        {{"dual-synchronized-no-rocket-fault",Pattern::Synchronized},true},
        {{"dual-independent-no-rocket-fault",Pattern::Independent},true}
    };
    std::cout<<"PATH,scenario,id,finish,cost,gap,port_stock,anchor_stock,Q600,inventory_H1\n";
    for(const auto& item : cases) {
        const auto& plan=item.split?dual:pooled;
        const auto& control=item.split?dual0:pooled0;
        for(int id=10001;id<=11000;++id) {
            const auto o=simulate(plan,item.sc,cfg,pathKey(id));
            std::cout<<"PATH,"<<item.sc.name<<","<<id<<","<<o.finish<<","<<o.cost<<","
                     <<gap(control,o)<<","<<o.stockPeak<<","<<o.anchorLanePeak<<","
                     <<o.q600<<","<<o.focalStock<<"\n";
        }
        std::cout.flush();
    }
}
