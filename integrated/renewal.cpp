#include <bits/stdc++.h>
using namespace std;
// Independent renewal calculation. Free windows before the next loss are geometric.
mt19937_64 gen(20261213);
geometric_distribution<int> waitLoss(.001);
int days[]={31,28,31,30,31,30,31,31,30,31,30,31};
int rates[]={54,3519,704,5900,379,379,487,920,271,162,1432,1432,1432};
struct Track{
 vector<int> date,month;
 void build(int j,bool fixed){
 int d=0;
 for(int m=0;m<2500;m++){
 int l=days[m%12],q=rates[j]*(m+1)/12-rates[j]*m/12;
 int used=q;
 if(fixed && j<10){
 if(j==0||j==5||j==8||j==9)used=0;
 if(j==4 && m<599)used=0;
 }
 if(j>=10 && m==0)used=0;
 for(int k=1;k<=used;k++){date.push_back(d+(k*l-1)/q);month.push_back(m);}
 d+=l;
 }
 }
 void add(vector<int>& count,int stop,int limit){
 int i=0,N=lower_bound(month.begin(),month.end(),limit)-month.begin();
 while(i<N){
 int f=min(N,i+waitLoss(gen));
 while(i<f){
 int m=month[i],e=i+1;
 int low=e,high=min(f,i+512);
 while(low<high){int mid=(low+high)/2;if(month[mid]==m)low=mid+1;else high=mid;}
 count[m]+=low-i;i=low;
 }
 if(f==N)break;
 i=f+1;
 if(stop){
 int a=upper_bound(date.begin()+i,date.begin()+N,date[f])-date.begin();
 int b=upper_bound(date.begin()+a,date.begin()+N,date[f]+stop)-date.begin();
 // All remaining same-day attempts still fly.
 while(i<a){int next=min(a,i+waitLoss(gen));count[month[i]]+=next-i;i=next+1;}
 i=b;
 }
 }
 }
};
int main(){
 Track all[13],fixed[10];
 for(int j=0;j<13;j++){all[j].build(j,false);if(j<10)fixed[j].build(j,true);}
 cout<<"stop,id,elevator,ground,flexible,flex600,hybridApprox\n";
 for(int stop:{0,3,4,5,6,14})for(int id=0;id<1000;id++){
 vector<int>a(2500),b(2500),c(2500);
 for(int j=0;j<13;j++)all[j].add(j<10?b:a,stop,j<10?950:2500);
 // For the six-site contract use exact 10,381 Kourou bookings concentrated in the fullest months.
 vector<int> order;
 for(int t=0;t<599;t++)order.push_back(t);
 auto slots=[](int t){return (t+1)*379/12-t*379/12;};
 stable_sort(order.begin(),order.end(),[&](int x,int y){return slots(x)>slots(y);});
 static Track k;
 if(k.date.empty()){
 vector<int> ks(599);int n=10381;
 for(int t:order){ks[t]=min(slots(t),n);n-=ks[t];}
 int day=0;for(int t=0;t<599;t++){for(int j=1;j<=ks[t];j++){k.month.push_back(t);k.date.push_back(day+(j*days[t%12]-1)/slots(t));}day+=days[t%12];}
 for(int i=0;i<(int)fixed[4].date.size();i++){k.date.push_back(fixed[4].date[i]);k.month.push_back(fixed[4].month[i]);}
 }
 for(int j:{1,2,3,4,6,7})(j==4?k:fixed[j]).add(c,stop,950);
 int e=0,g=0,h=0,r=0,aa=0,bb=0,cc=0,x=0;
 for(int t=0;t<2500;t++){
 aa+=a[t];bb+=b[t];cc+=c[t];
 if(!e&&aa>=800000)e=t+2;
 if(!g&&bb>=800000)g=t+2;
 if(!r&&aa+bb>=800000)r=t+2;
 if(!h&&aa>=214082&&cc>=585918)h=t+2;
 if(t==598)x=aa+bb;
 }
 cout<<stop<<","<<id<<","<<e<<","<<g<<","<<r<<","<<x<<","<<h<<"\n";
 }
}
