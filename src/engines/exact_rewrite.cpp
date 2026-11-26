// Bounded multi-output arithmetic synthesis. Beam pruning is heuristic.
// stdin: nInputs nGoals maxSteps valueLimit beam milliseconds seed; inputs; goals
// stdout: operation_count or -1, then: value op operand1 operand2
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <map>
#include <random>
#include <set>
#include <string>
#include <unordered_set>
#include <vector>
using U=uint64_t;using W=unsigned __int128;
struct Op{U v,a,b;char op;};
struct State{std::vector<U> values;std::vector<Op> path;int missing,links;uint64_t tie;};
bool has(const std::vector<U>&v,U x){return std::binary_search(v.begin(),v.end(),x);}
std::string key(const std::vector<U>&v){return std::string(reinterpret_cast<const char*>(v.data()),v.size()*sizeof(U));}
int main(){int ni,ng,depth,width,ms;U limit,seed;if(!(std::cin>>ni>>ng>>depth>>limit>>width>>ms>>seed))return 2;
 std::vector<U> input(ni),goals(ng);for(auto&v:input)std::cin>>v;for(auto&v:goals)std::cin>>v;
 std::sort(input.begin(),input.end());input.erase(std::unique(input.begin(),input.end()),input.end());
 std::sort(goals.begin(),goals.end());goals.erase(std::unique(goals.begin(),goals.end()),goals.end());
 auto missing=[&](const std::vector<U>&v){int n=0;for(U t:goals)n+=!has(v,t);return n;};
 auto output=[](const std::vector<Op>&p){std::cout<<p.size()<<'\n';for(auto&o:p)std::cout<<o.v<<' '<<o.op<<' '<<o.a<<' '<<o.b<<'\n';};
 if(!missing(input)){output({});return 0;}
 std::mt19937_64 rng(seed);std::vector<State> frontier={{input,{},missing(input),0,0}};std::unordered_set<std::string> visited;visited.insert(key(input));
 auto start=std::chrono::steady_clock::now();auto expired=[&](){return std::chrono::duration_cast<std::chrono::milliseconds>(std::chrono::steady_clock::now()-start).count()>=ms;};
 for(int step=0;step<depth&&!expired();step++){
  std::vector<State> next;
  for(auto&s:frontier){if(expired())break;std::map<U,Op> operations;
   auto add=[&](W v,char op,U a,U b){if(v&&v<=limit&&!has(s.values,(U)v))operations.emplace((U)v,Op{(U)v,a,b,op});};
   for(size_t i=0;i<s.values.size();i++)for(size_t j=i;j<s.values.size();j++){
    U a=s.values[i],b=s.values[j];add((W)a+b,'+',a,b);add((W)a*b,'*',a,b);if(b>a)add(b-a,'-',b,a);if(b%a==0)add(b/a,'/',b,a);
   }
   for(auto&entry:operations){auto&o=entry.second;State q=s;q.values.insert(std::lower_bound(q.values.begin(),q.values.end(),o.v),o.v);q.path.push_back(o);q.missing=missing(q.values);if(q.missing>depth-step-1)continue;
    if(!q.missing){output(q.path);return 0;}if(!visited.insert(key(q.values)).second)continue;
    q.links=0;for(U t:goals)if(!has(q.values,t))for(U a:q.values){
     if((t>a&&has(q.values,t-a))||((W)t+a<=limit&&has(q.values,t+a))||(a>t&&has(q.values,a-t))||(t%a==0&&has(q.values,t/a))||((W)t*a<=limit&&has(q.values,t*a))||(a%t==0&&has(q.values,a/t))){q.links++;break;}
    }
    q.tie=rng();next.push_back(std::move(q));
   }
  }
  auto cmp=[](const State&a,const State&b){if(a.missing!=b.missing)return a.missing<b.missing;if(a.links!=b.links)return a.links>b.links;return a.tie<b.tie;};
  if(next.size()>(size_t)width){std::nth_element(next.begin(),next.begin()+width,next.end(),cmp);next.resize(width);}std::sort(next.begin(),next.end(),cmp);frontier=std::move(next);if(frontier.empty())break;
 }
 std::cout<<-1<<'\n';return 0;
}
