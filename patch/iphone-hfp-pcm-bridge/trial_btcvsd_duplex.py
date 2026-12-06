import sys,time,subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent/'frida-py'))
import frida
d=frida.get_device_manager().add_remote_device('127.0.0.1:27042')
p=next(p for p in d.enumerate_processes() if p.name=='android.hardware.audio.service.mediatek')
s=d.attach(p.pid)
j=s.create_script(r'''
const m=Process.enumerateModules().find(m=>m.name.includes('tinyalsa'));
function fn(n,r,a){return new NativeFunction(m.getExportByName(n),r,a);}
const mo=fn('mixer_open','pointer',['uint']), mc=fn('mixer_close','void',['pointer']);
const ctl=fn('mixer_get_ctl_by_name','pointer',['pointer','pointer']);
const gv=fn('mixer_ctl_get_value','int',['pointer','uint']);
const sv=fn('mixer_ctl_set_value','int',['pointer','uint','int']);
const po=fn('pcm_open','pointer',['uint','uint','uint','pointer']);
const ready=fn('pcm_is_ready','int',['pointer']),err=fn('pcm_get_error','pointer',['pointer']);
const prepare=fn('pcm_prepare','int',['pointer']),start=fn('pcm_start','int',['pointer']);
const stop=fn('pcm_stop','int',['pointer']),close=fn('pcm_close','int',['pointer']);
const read=fn('pcm_read','int',['pointer','pointer','uint']);
let mix=NULL,pcm=NULL,saved=[];
const hal=Process.getModuleByName('audio.primary.mediatek.so');
function hf(n,r,a){return new NativeFunction(hal.getExportByName(n),r,a);}
const instance=hf('_ZN7android18AudioBTCVSDControl11getInstanceEv','pointer',[]);
const mode=hf('_ZN7android18AudioBTCVSDControl14BT_SCO_SetModeEj','void',['pointer','uint']);
const begin=hf('_ZN7android18AudioBTCVSDControl15BT_SCO_RX_BeginEi','void',['pointer','int']);
const end=hf('_ZN7android18AudioBTCVSDControl13BT_SCO_RX_EndEi','void',['pointer','int']);
const work=hf('_ZN7android18AudioBTCVSDControl24BT_SCO_RX_GetCVSDWorkBufEv','pointer',['pointer']);
const decode=hf('_ZN7android18AudioBTCVSDControl21btsco_process_RX_MSBCEPvPjS1_S2_S1_h','void',['pointer','pointer','pointer','pointer','pointer','pointer','uchar']);
let controller=NULL,oldMode=0,initialized=false;
const txbegin=hf('_ZN7android18AudioBTCVSDControl15BT_SCO_TX_BeginEijj','void',['pointer','int','uint','uint']);
const txend=hf('_ZN7android18AudioBTCVSDControl13BT_SCO_TX_EndEi','void',['pointer','int']);
const txwork=hf('_ZN7android18AudioBTCVSDControl24BT_SCO_TX_GetCVSDWorkBufEv','pointer',['pointer']);
const encode=hf('_ZN7android18AudioBTCVSDControl21btsco_process_TX_MSBCEPvPjS1_S2_S1_','void',['pointer','pointer','pointer','pointer','pointer','pointer']);
const pw=fn('pcm_write','int',['pointer','pointer','uint']);
let txpcm=NULL,txinitialized=false;
const libc=Process.getModuleByName('libc.so');
const socket=new NativeFunction(libc.getExportByName('socket'),'int',['int','int','int']);
const connect=new NativeFunction(libc.getExportByName('connect'),'int',['int','pointer','uint']);
const sendpcm=new NativeFunction(libc.getExportByName('send'),'long',['int','pointer','ulong','int']);
const closefd=new NativeFunction(libc.getExportByName('close'),'int',['int']);
const recvpcm=new NativeFunction(libc.getExportByName('recv'),'long',['int','pointer','ulong','int']);
let fd=-1;
rpc.exports={begin(){
 fd=socket(1,1,0);if(fd<0)throw Error('unix socket failed');
 const address=Memory.alloc(110);address.writeByteArray(new Uint8Array(110));address.writeU16(1);
 address.add(3).writeUtf8String('fixo_hfp_pcm');
 if(connect(fd,address,15)!==0)throw Error('local playback connection failed');
 mix=mo(0);if(mix.isNull())throw Error('mixer open');
 for(const [name,value] of [['BTCVSD Band',1],['BTCVSD Bypass Switch',0]]){
  const c=ctl(mix,Memory.allocUtf8String(name));if(c.isNull())throw Error('missing '+name);
  saved.push([c,gv(c,0)]);const r=sv(c,0,value);send({control:name,old:saved[saved.length-1][1],value,result:r});if(r<0)throw Error('control failed');
 }
 controller=instance();oldMode=controller.add(0x1b8).readU32();mode(controller,1);begin(controller,0);initialized=true;
 const cfg=Memory.alloc(64);cfg.writeByteArray(new Uint8Array(64));
 [1,16000,480,4,0,1,0,0,0,0].forEach((v,i)=>cfg.add(i*4).writeU32(v));
 pcm=po(0,85,0x10000000,cfg);
 if(pcm.isNull())return {stage:'open',error:'null'};
 if(!ready(pcm))return {stage:'open',error:err(pcm).readUtf8String()};
 const r=prepare(pcm);if(r!==0)return {stage:'prepare',result:r,error:err(pcm).readUtf8String()};
 const t=start(pcm);if(t!==0)return {stage:'start',result:t,error:err(pcm).readUtf8String()};
 txbegin(controller,0,16000,1);txinitialized=true;
 txpcm=po(0,85,0,cfg);if(txpcm.isNull()||!ready(txpcm))throw Error('TX PCM open failed');
 const pr=prepare(txpcm);if(pr!==0)throw Error('TX prepare failed '+pr);
 return {stage:'start',result:t,txReady:true};
},sample(){
 const b=Memory.alloc(320),input=Memory.alloc(64),output=Memory.alloc(1024),il=Memory.alloc(4),ol=Memory.alloc(4);
 let packets=0,markedValid=0,outBytes=0,nonzeroSamples=0,energy=0,reads=0,peak=0,h2Headers=0,txFrames=0,micEnergy=0,micPeak=0;
 const mic=Memory.alloc(240),encoded=Memory.alloc(180),mil=Memory.alloc(4),mol=Memory.alloc(4);
 const deadline=Date.now()+12000;
 try{for(let batch=0;batch<500 && Date.now()<deadline;batch++){
  const r=read(pcm,b,320);if(r!==0)return {stage:'read',result:r,reads,packets,outBytes};reads++;
  for(let i=0;i<10;i++){
   const src=b.add(i*32);input.writeByteArray(src.readByteArray(30));il.writeU32(30);ol.writeU32(240);output.writeByteArray(new Uint8Array(1024));
   const valid=src.add(30).readU8();if(valid)markedValid++;packets++;
   if(src.readU8()===1 && (src.add(1).readU8()&15)===8)h2Headers++;
   decode(controller,input,il,output,ol,work(controller),valid);
   const n=ol.readU32();if(n>1024)throw Error('unexpected output length '+n);outBytes+=n;
   if(n>0){let off=0;while(off<n){const wrote=Number(sendpcm(fd,output.add(off),n-off,0x4000));if(wrote<=0)throw Error('local audio send failed');off+=wrote;}}
   const a=new Int16Array(output.readByteArray(n-n%2));for(const v of a){if(v)nonzeroSamples++;energy+=v*v;peak=Math.max(peak,Math.abs(v));}
  }
  for(let f=0;f<5;f++){
   let got=0;while(got<240){const n=Number(recvpcm(fd,mic.add(got),240-got,0));if(n<=0)throw Error('mic socket read failed');got+=n;}
   const ma=new Int16Array(mic.readByteArray(240));for(const v of ma){micEnergy+=v*v;micPeak=Math.max(micPeak,Math.abs(v));}
   mil.writeU32(240);mol.writeU32(60);encoded.writeByteArray(new Uint8Array(180));
   encode(controller,mic,mil,encoded,mol,txwork(controller));const en=mol.readU32();
   if(en!==60)throw Error('unexpected TX bytes '+en);
   const wr=pw(txpcm,encoded,en);if(wr!==0)throw Error('TX write '+err(txpcm).readUtf8String());txFrames++;
   mic.writeByteArray(new Uint8Array(240));encoded.writeByteArray(new Uint8Array(180));
  }
 }}finally{b.writeByteArray(new Uint8Array(320));input.writeByteArray(new Uint8Array(64));output.writeByteArray(new Uint8Array(1024));}
 return {reads,packets,markedValid,h2Headers,outBytes,nonzeroSamples,peak,rms:outBytes?Math.sqrt(energy/(outBytes/2)):0,txFrames,micPeak,micRms:txFrames?Math.sqrt(micEnergy/(txFrames*120)):0};
},end(){
 if(fd>=0){closefd(fd);fd=-1;}
 if(!txpcm.isNull()){stop(txpcm);close(txpcm);txpcm=NULL;}
 if(txinitialized){txend(controller,0);txinitialized=false;}
 if(!pcm.isNull()){stop(pcm);close(pcm);pcm=NULL;}
 if(initialized){end(controller,0);mode(controller,oldMode?1:0);initialized=false;}
 for(const [c,v] of saved.reverse())sv(c,0,v);saved=[];
 if(!mix.isNull()){mc(mix);mix=NULL;}return 'restored';
}};
''')
j.on('message',lambda m,data:print(m.get('payload',m),flush=True))
try:
 adb=r'C:\Users\GY\Desktop\platform-tools\adb.exe'
 subprocess.check_call([adb,'-s','HA2FNXNQ','shell','su','-c','CLASSPATH=/data/local/tmp/HfpPcmSpeaker.jar app_process /system/bin HfpPcmSpeaker mode 0'])
 j.load(); result=j.exports_sync.begin();print(result,flush=True)
 if len(sys.argv)>1 and sys.argv[1]=='sample' and result.get('stage')=='start' and result.get('result')==0:
  print(j.exports_sync.sample(),flush=True)
 print(subprocess.check_output([r'C:\Users\GY\Desktop\platform-tools\adb.exe','-s','HA2FNXNQ','shell','su','-c','cat /proc/interrupts'],text=True).split('BTCVSD')[0][-160:],flush=True)
finally:
 try:print(j.exports_sync.end(),flush=True)
 finally:
  s.detach()
  state=subprocess.check_output([adb,'-s','HA2FNXNQ','shell','dumpsys','audio'],text=True)
  import re
  match=re.search(r'mAudioModeOwner:.*?mMode=(MODE_\w+)',state)
  modes={'MODE_IN_CALL':2,'MODE_IN_COMMUNICATION':3,'MODE_RINGTONE':1,'MODE_NORMAL':0}
  restore=modes.get(match.group(1),0) if match else 0
  subprocess.call([adb,'-s','HA2FNXNQ','shell','su','-c',f'CLASSPATH=/data/local/tmp/HfpPcmSpeaker.jar app_process /system/bin HfpPcmSpeaker mode {restore}'])
