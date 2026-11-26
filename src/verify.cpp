// Independent exact replay. Text protocol: register_count limit starting_count;
// starting values; target_count targets; instruction_count; op i j d per line.
#include <array>
#include <cstdint>
#include <iostream>
#include <set>
#include <stdexcept>
using U=std::uint64_t;
int main(int argc,char**argv){bool trace=argc>1&&std::string(argv[1])=="--trace";try{
 int nr,ns,nt,n; U limit; if(!(std::cin>>nr>>limit>>ns)) throw std::runtime_error("header");
 if(nr!=48||ns<1||ns>nr||limit>1000000000000000000ULL)throw std::runtime_error("limits");
 std::array<U,48> r{}; std::array<bool,48> defined{}; std::set<U> seen,targets;
 for(int k=0;k<ns;k++){std::cin>>r[k];if(!r[k]||r[k]>limit)throw std::runtime_error("initial");defined[k]=true;seen.insert(r[k]);}
 std::cin>>nt;for(int k=0;k<nt;k++){U t;std::cin>>t;targets.insert(t);}
 std::cin>>n;if(n<0||n>4096)throw std::runtime_error("instructions");
 for(int k=0;k<n;k++){char op;int i,j,d;std::cin>>op>>i>>j>>d;
  if(!std::cin||i<0||i>=nr||j<0||j>=nr||d<0||d>=nr||!defined[i]||!defined[j])throw std::runtime_error("register");
  U a=r[i],b=r[j],v=0;unsigned __int128 wide;
  switch(op){
   case '+':wide=(unsigned __int128)a+b;if(wide>limit)throw std::runtime_error("sum");v=(U)wide;break;
   case '*':wide=(unsigned __int128)a*b;if(wide>limit)throw std::runtime_error("product");v=(U)wide;break;
   case '-':if(a<=b)throw std::runtime_error("difference");v=a-b;break;
   case '/':if(!b||a%b)throw std::runtime_error("quotient");v=a/b;break;
   default:throw std::runtime_error("operator");
  }
  if(!v||v>limit)throw std::runtime_error("value");r[d]=v;defined[d]=true;seen.insert(v);
  if(trace){for(int z=0;z<nr;z++){if(z)std::cerr<<' ';if(defined[z])std::cerr<<r[z];else std::cerr<<"-";}std::cerr<<'\n';}
 }
 for(U t:targets)if(!seen.count(t))throw std::runtime_error("coverage");
 std::cout<<n<<'\n';return 0;
}catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 1;}}
