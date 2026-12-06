import android.content.*;
import android.media.*;
import android.net.*;
import android.os.*;
import java.io.*;
import java.lang.reflect.*;
import java.util.concurrent.TimeUnit;
import java.lang.Process;
import android.bluetooth.*;

public class HfpAutoBridge {
 static String dir;static AudioManager am;static Session current;
 static volatile int hfpVolume=-1;
 static long codecEpoch=-1,lastRateAt=-10000;static int sampleRate;
 static boolean desiredAudioOn;static long audioEpoch;static int startupRetries;
 static void log(String s){System.out.println(SystemClock.elapsedRealtime()+" "+s);}
 static void mode(int v){try{Method m=Class.forName("android.media.AudioSystem").getDeclaredMethod("setPhoneState",int.class,int.class);m.setAccessible(true);log("MODE="+v+" result="+m.invoke(null,v,1000));}catch(Exception e){log("MODE_ERROR "+e);}}
 static int initialVolume(){
  try{Class<?> sm=Class.forName("android.os.ServiceManager");Object binder=sm.getDeclaredMethod("getService",String.class).invoke(null,"audio");
   Class<?> api=Class.forName("android.media.IAudioService");Object service=Class.forName("android.media.IAudioService$Stub").getDeclaredMethod("asInterface",android.os.IBinder.class).invoke(null,binder);
   int index=(Integer)api.getDeclaredMethod("getStreamVolume",int.class).invoke(service,0);
   int max=(Integer)api.getDeclaredMethod("getStreamMaxVolume",int.class).invoke(service,0);
   int value=max>0?Math.max(0,Math.min(15,Math.round(index*15f/max))):15;
   log("INITIAL_VOICE_VOLUME="+index+"/"+max+" hfp="+value);return value;
  }catch(Exception e){log("VOLUME_QUERY_ERROR "+e);return 15;}
 }
 static void volumeFromMonitor(String line){int p=line.indexOf("hfp_volume=");if(p<0)return;
  try{String number=line.substring(p+11).trim().split("[^0-9]",2)[0];int value=Integer.parseInt(number);if(value<0||value>15)return;hfpVolume=value;log("PCM_GAIN_HFP_VOLUME="+value);}
  catch(Exception e){log("VOLUME_PARSE_ERROR");}
 }
 static synchronized void state(int v){
  log("HFP_AUDIO_STATE="+v);
  if(v==2){if(!desiredAudioOn){audioEpoch++;startupRetries=0;if(sampleRate==16000&&SystemClock.elapsedRealtime()-lastRateAt<=2000)codecEpoch=audioEpoch;}desiredAudioOn=true;if(current==null){if(codecReady())startLatest();else log("WAIT_HFP_CODEC epoch="+audioEpoch);}}
  else if(v==0){desiredAudioOn=false;codecEpoch=-1;lastRateAt=-10000;if(current!=null)current.finish();}
 }
 static boolean codecReady(){return codecEpoch==audioEpoch&&sampleRate==16000;}
 static synchronized void codecFromMonitor(String line){String key="hfp_set_sampling_rate=";int p=line.indexOf(key);if(p<0)return;
  try{sampleRate=Integer.parseInt(line.substring(p+key.length()).trim().split("[^0-9]",2)[0]);lastRateAt=SystemClock.elapsedRealtime();
   if(sampleRate!=16000){log("UNSUPPORTED_HFP_CODEC_RATE="+sampleRate);return;}
   if(desiredAudioOn){codecEpoch=audioEpoch;if(current==null){startupRetries=0;log("START_ON_CODEC_READY epoch="+audioEpoch);startLatest();}}
  }catch(Exception e){log("CODEC_PARSE_ERROR");}
 }
 static void startLatest(){current=new Session(audioEpoch,startupRetries);log("SESSION_START epoch="+audioEpoch);current.start();}
 static class Session extends Thread {
  final long epoch;final int retry;Session(long epoch,int retry){this.epoch=epoch;this.retry=retry;}
  volatile boolean running=true;volatile LocalSocket socket;volatile LocalServerSocket server;volatile AudioRecord mic;volatile AudioTrack track;Process injector;
  void finish(){running=false;try{if(socket!=null)socket.close();}catch(Exception e){}try{if(server!=null)server.close();}catch(Exception e){}try{if(mic!=null)mic.stop();}catch(Exception e){}try{if(track!=null)track.pause();}catch(Exception e){}}
  public void run(){Thread up=null;
   try{
    server=new LocalServerSocket("fixo_hfp_pcm");
    Process find=new ProcessBuilder("/system/bin/pidof","android.hardware.audio.service.mediatek").start();String pid=new BufferedReader(new InputStreamReader(find.getInputStream())).readLine();
    if(pid==null||!pid.trim().matches("[0-9]+"))throw new IOException("HAL missing");if(!running)return;
    SystemClock.sleep(900+retry*1500);if(!running)return;
    mode(3);injector=new ProcessBuilder(dir+"/frida-inject","-p",pid.trim(),"-s",dir+"/bridge.js","-R","v8").redirectErrorStream(true).redirectOutput(ProcessBuilder.Redirect.appendTo(new File(dir,"native.log"))).start();
    Thread watch=new Thread(()->{SystemClock.sleep(10000);if(socket==null&&running){log("ATTACH_TIMEOUT");finish();}});watch.setDaemon(true);watch.start();
    socket=server.accept();socket.setSoTimeout(4000);if(!running)return;
    int min=AudioTrack.getMinBufferSize(16000,AudioFormat.CHANNEL_OUT_MONO,AudioFormat.ENCODING_PCM_16BIT);
    track=new AudioTrack.Builder().setAudioAttributes(new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_VOICE_COMMUNICATION).setContentType(AudioAttributes.CONTENT_TYPE_SPEECH).build()).setAudioFormat(new AudioFormat.Builder().setSampleRate(16000).setChannelMask(AudioFormat.CHANNEL_OUT_MONO).setEncoding(AudioFormat.ENCODING_PCM_16BIT).build()).setBufferSizeInBytes(Math.max(min,6400)).setTransferMode(AudioTrack.MODE_STREAM).build();
    if(hfpVolume<0)hfpVolume=initialVolume();track.setVolume(0.35f);track.play();
    mic=new AudioRecord.Builder().setAudioSource(MediaRecorder.AudioSource.MIC).setAudioFormat(new AudioFormat.Builder().setSampleRate(16000).setChannelMask(AudioFormat.CHANNEL_IN_MONO).setEncoding(AudioFormat.ENCODING_PCM_16BIT).build()).setBufferSizeInBytes(6400).build();mic.startRecording();
    up=new Thread(()->{byte[] b=new byte[480];long bytes=0;try{OutputStream out=socket.getOutputStream();while(running){int n=mic.read(b,0,b.length);if(n<=0)throw new IOException("mic="+n);out.write(b,0,n);bytes+=n;java.util.Arrays.fill(b,(byte)0);}}catch(Exception e){if(running)log("MIC_ERROR "+e);}finally{java.util.Arrays.fill(b,(byte)0);log("MIC_BYTES="+bytes);finish();}});up.start();log("BRIDGE_STARTED");
    byte[] b=new byte[1922];long bytes=0;int carry=0;long statsTime=SystemClock.elapsedRealtime();int pcmPeak=0;
    try{InputStream in=socket.getInputStream();while(running){
     int n=in.read(b,carry,1920);if(n<0)break;if(n==0)continue;n+=carry;int aligned=n&~1;byte last=b[n-1];
     HfpPcmGain.apply(b,aligned,hfpVolume);for(int i=0;i<aligned;i+=2){int v=(short)((b[i]&255)|((b[i+1]&255)<<8));pcmPeak=Math.max(pcmPeak,Math.abs(v));}int off=0;
     while(off<aligned&&running){int w=track.write(b,off,aligned-off);if(w<=0||(w&1)!=0)throw new IOException("speaker="+w);off+=w;}
     bytes+=aligned;if(SystemClock.elapsedRealtime()-statsTime>=4000){AudioDeviceInfo routed=track.getRoutedDevice();log("PCM_STATS bytes="+bytes+" peak="+pcmPeak+" volume="+hfpVolume+" deviceType="+(routed==null?-1:routed.getType()));statsTime=SystemClock.elapsedRealtime();pcmPeak=0;}java.util.Arrays.fill(b,(byte)0);carry=n&1;if(carry!=0)b[0]=last;
    }}finally{java.util.Arrays.fill(b,(byte)0);log("SPEAKER_BYTES="+bytes);}

   }catch(Exception e){if(running)log("BRIDGE_ERROR "+e);}
   finally{finish();try{if(up!=null)up.join(1500);}catch(Exception e){}try{if(mic!=null)mic.release();}catch(Exception e){}try{if(track!=null){track.stop();track.release();}}catch(Exception e){}
    try{if(injector!=null&&!injector.waitFor(1800,TimeUnit.MILLISECONDS)){injector.destroy();if(!injector.waitFor(1000,TimeUnit.MILLISECONDS))injector.destroyForcibly();}}catch(Exception e){}
    int restore=0;try{Process dump=new ProcessBuilder("/system/bin/dumpsys","audio").start();BufferedReader r=new BufferedReader(new InputStreamReader(dump.getInputStream()));String line;while((line=r.readLine())!=null)if(line.contains("mAudioModeOwner:")){if(line.contains("MODE_IN_CALL"))restore=2;else if(line.contains("MODE_IN_COMMUNICATION"))restore=3;else if(line.contains("MODE_RINGTONE"))restore=1;}}catch(Exception e){log("MODE_RESTORE_QUERY_ERROR "+e);}
    mode(restore);log("BRIDGE_STOPPED");synchronized(HfpAutoBridge.class){
     if(current==this){
      current=null;
      if(desiredAudioOn&&audioEpoch!=epoch&&codecReady()){startupRetries=0;log("REPLAY_PENDING_ON old="+epoch+" new="+audioEpoch);startLatest();}
      else if(desiredAudioOn&&codecReady()&&startupRetries<2){startupRetries++;log("RETRY_WHILE_AUDIO_ON attempt="+startupRetries);startLatest();}
      else if(desiredAudioOn)log("RETRY_LIMIT_REACHED waiting for next HFP connection");
     }
    }
   }
  }
 }
 public static void main(String[] args)throws Exception{
  dir=args[0];
  Thread monitor=new Thread(()->{while(true){try{
   Process find=new ProcessBuilder("/system/bin/pidof","android.hardware.audio.service.mediatek").start();String pid=new BufferedReader(new InputStreamReader(find.getInputStream())).readLine();
   if(pid==null||!pid.trim().matches("[0-9]+")){SystemClock.sleep(3000);continue;}
   Process nativeMonitor=new ProcessBuilder(dir+"/frida-inject","-p",pid.trim(),"-s",dir+"/monitor.js","-R","v8").redirectErrorStream(true).start();
   BufferedReader lines=new BufferedReader(new InputStreamReader(nativeMonitor.getInputStream()));String line;
   while((line=lines.readLine())!=null){log("MONITOR "+line);volumeFromMonitor(line);codecFromMonitor(line);if(line.contains("FIXO_HFP_ON"))state(2);else if(line.contains("FIXO_HFP_OFF"))state(0);}
  }catch(Exception e){log("MONITOR_ERROR "+e);}state(0);SystemClock.sleep(3000);}},"hfp-monitor");monitor.start();
  log("READY native HFP monitor");monitor.join();
 }
}
