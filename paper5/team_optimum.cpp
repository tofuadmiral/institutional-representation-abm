// Exact ex ante team optimum for four labeled desks with private types drawn without replacement.
// Compile with g++ -O3 -std=c++17. The final desk may choose a different action for each type.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdio>
#include <set>
using Strategy=std::array<int,4>;
constexpr int gain[]={3,5,8,11,7,12,4,9}, loss[]={5,9,3,8,14,5,11,9};
static int score[8][8][8][8][16];
int payoff(Strategy t,int mask) {
    int top=0,second=0,value=0;
    for (int desk=0;desk<4;desk++) if ((mask>>desk)&1) {
        int i=t[desk], d=gain[i]+loss[i];
        value-=loss[i];
        if (d>top) {second=top; top=d;} else if (d>second) second=d;
    }
    return value+top+second;
}
int main() {
    for (int a=0;a<8;a++) for (int b=0;b<8;b++) for (int c=0;c<8;c++) for(int d=0;d<8;d++)
        for(int m=0;m<16;m++) score[a][b][c][d][m]=payoff({a,b,c,d},m);
    int best=-100000, triples=0; std::set<Strategy> optimal;
    for(int pa=0;pa<256;pa++) for(int pb=pa;pb<256;pb++) {
        // base[d][y] sums over the first three types with desk 3 always shared (index 2).
        // delta[c][d][y] is the change if desk 3 specializes on private type c.
        int base[8][2]{},delta[8][8][2]{};
        for(int a=0;a<8;a++) for(int b=0;b<8;b++) if (a!=b) {
            int ab=((pa>>a)&1)+2*((pb>>b)&1);
            for(int c=0;c<8;c++) if (a!=c && b!=c)
                for(int d=0;d<8;d++) if(d!=a && d!=b && d!=c)
                    for(int y=0;y<2;y++) {
                        int s=score[a][b][c][d][ab+8*y];
                        base[d][y]+=s;
                        delta[c][d][y]+=score[a][b][c][d][ab+4+8*y]-s;
                    }
        }
        // Evaluate every third policy using Gray code; successive policies change one type's choice.
        int prev=0;
        for(int n=0;n<256;n++) {
            int pc=n^(n>>1);
            if(n) {
                int bit=__builtin_ctz(prev^pc), sign=((pc>>bit)&1)?1:-1;
                for(int d=0;d<8;d++) for(int y=0;y<2;y++) base[d][y]+=sign*delta[bit][d][y];
            }
            prev=pc;
            if(pc<pb) continue; // symmetry of desk labels in total welfare
            ++triples;
            int val=0, pd=0,ties=0;
            for(int d=0;d<8;d++) {
                val+=std::max(base[d][0],base[d][1]);
                if(base[d][1]>base[d][0]) pd|=1<<d;
                if(base[d][1]==base[d][0]) ties|=1<<d;
            }
            // Cross-check an independently evaluated set of triple optima against
            // the expected payoff of the constructed fourth-desk best response.
            if(triples%32749==0) {
                int direct=0;
                for(int a=0;a<8;a++) for(int b=0;b<8;b++) if(a!=b)
                    for(int c=0;c<8;c++) if(c!=a && c!=b)
                        for(int d=0;d<8;d++) if(d!=a && d!=b && d!=c) {
                            int mask=((pa>>a)&1)+2*((pb>>b)&1)+4*((pc>>c)&1)+8*((pd>>d)&1);
                            direct+=payoff({a,b,c,d},mask);
                        }
                assert(direct==val);
            }
            if(val<best) continue;
            if(val>best) {best=val;optimal.clear();}
            for(int sub=ties;;sub=(sub-1)&ties) {
                Strategy p={pa,pb,pc,pd|sub};
                std::sort(p.begin(),p.end());optimal.insert(p);
                if(!sub) break;
            }
        }
    }
    assert(triples==258*257*256/6);
    std::printf("optimal_sum %d ordered_deals 1680 policy_multisets %zu\n",best,optimal.size());
    for(auto p:optimal) std::printf("%d %d %d %d\n",p[0],p[1],p[2],p[3]);
}
