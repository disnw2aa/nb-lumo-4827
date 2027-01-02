/* tinyasr_cli ASR.tzf VAD.onnx LANG THREADS JOB... : for every JOB reads JOB.f32 (16 kHz mono float) and JOB.txt (hint, may be empty); prints "index [words]" */
#include "tinyasr.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static char *rd(const char *b,const char *x,long *n){char p[4096];snprintf(p,sizeof p,"%s%s",b,x);FILE*f=fopen(p,"rb");if(!f)return NULL;fseek(f,0,SEEK_END);*n=ftell(f);rewind(f);char*q=calloc(1,*n+4);if(fread(q,1,*n,f)!=(size_t)*n){fclose(f);return NULL;}fclose(f);return q;}
int main(int c,char**v){if(c>1&&!strcmp(v[1],"--ok")){printf("%u\n",tinyasr_version());return 0;}if(c<6)return 2;char e[512]="";
tinyasr_models*m=tinyasr_load_file(v[1],v[2],e,512);if(!m){fprintf(stderr,"%s\n",e);return 1;}tinyasr_set_threads(m,atoi(v[4]));
for(int i=5;i<c;i++){long n=0,h=0;char*p=rd(v[i],".f32",&n),*t=rd(v[i],".txt",&h);if(!p){fprintf(stderr,"no audio\n");return 1;}
tinyasr_file*s=tinyasr_file_new(m,v[3],4,e,512);if(!s){fprintf(stderr,"%s\n",e);return 1;}if(t&&h>0)tinyasr_file_set_context(s,t,NULL,NULL,0);
tinyasr_file_push(s,(float*)p,n/4);tinyasr_file_finish(s);const char*r;while((r=tinyasr_file_next(s)))printf("%d %s\n",i-5,r);tinyasr_file_free(s);free(p);free(t);}return 0;}
