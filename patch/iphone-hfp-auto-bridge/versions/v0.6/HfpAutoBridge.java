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
 static boolean desiredAudioOn;static long audioEpoch;static int startupRetries;
 static void log(String s){System.out.println(SystemClock.elapsedRealtime()+" "+s);}
 static void mode(int v){try{Method m=Class.forName("android.media.AudioSystem").getDeclaredMethod("setPhoneState",int.class,int.class);m.setAccessible(true);log("MODE="+v+" result="+m.invoke(null,v,1000));}catch(Exception e){log("MODE_ERROR "+e);}}
 static synchronized void state(int v){
  log("HFP_AUDIO_STATE="+v);
  if(v==2){if(!desiredAudioOn){audioEpoch++;startupRetries=0;}desiredAudioOn=true;if(current==null)startLatest();}
  else if(v==0){desiredAudioOn=false;if(current!=null)current.finish();}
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
    mode(2);injector=new ProcessBuilder(dir+"/frida-inject","-p",pid.trim(),"-s",dir+"/bridge.js","-R","v8").redirectErrorStream(true).redirectOutput(ProcessBuilder.Redirect.appendTo(new File(dir,"native.log"))).start();
    Thread watch=new Thread(()->{SystemClock.sleep(10000);if(socket==null&&running){log("ATTACH_TIMEOUT");finish();}});watch.setDaemon(true);watch.start();
    socket=server.accept();socket.setSoTimeout(4000);if(!running)return;
    int min=AudioTrack.getMinBufferSize(16000,AudioFormat.CHANNEL_OUT_MONO,AudioFormat.ENCODING_PCM_16BIT);
    track=new AudioTrack.Builder().setAudioAttributes(new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_VOICE_COMMUNICATION).setContentType(AudioAttributes.CONTENT_TYPE_SPEECH).build()).setAudioFormat(new AudioFormat.Builder().setSampleRate(16000).setChannelMask(AudioFormat.CHANNEL_OUT_MONO).setEncoding(AudioFormat.ENCODING_PCM_16BIT).build()).setBufferSizeInBytes(Math.max(min,6400)).setTransferMode(AudioTrack.MODE_STREAM).build();
    track.setVolume(0.35f);track.play();
    mic=new AudioRecord.Builder().setAudioSource(MediaRecorder.AudioSource.MIC).setAudioFormat(new AudioFormat.Builder().setSampleRate(16000).setChannelMask(AudioFormat.CHANNEL_IN_MONO).setEncoding(AudioFormat.ENCODING_PCM_16BIT).build()).setBufferSizeInBytes(6400).build();mic.startRecording();
    up=new Thread(()->{byte[] b=new byte[480];long bytes=0;try{OutputStream out=socket.getOutputStream();while(running){int n=mic.read(b,0,b.length);if(n<=0)throw new IOException("mic="+n);out.write(b,0,n);bytes+=n;java.util.Arrays.fill(b,(byte)0);}}catch(Exception e){if(running)log("MIC_ERROR "+e);}finally{java.util.Arrays.fill(b,(byte)0);log("MIC_BYTES="+bytes);finish();}});up.start();log("BRIDGE_STARTED");
    byte[] b=new byte[1920];long bytes=0;try{InputStream in=socket.getInputStream();while(running){int n=in.read(b);if(n<0)break;int off=0;while(off<n&&running){int w=track.write(b,off,n-off);if(w<=0)throw new IOException("speaker="+w);off+=w;}bytes+=n;java.util.Arrays.fill(b,(byte)0);}}finally{java.util.Arrays.fill(b,(byte)0);log("SPEAKER_BYTES="+bytes);}
   }catch(Exception e){if(running)log("BRIDGE_ERROR "+e);}
   finally{finish();try{if(up!=null)up.join(1500);}catch(Exception e){}try{if(mic!=null)mic.release();}catch(Exception e){}try{if(track!=null){track.stop();track.release();}}catch(Exception e){}
    try{if(injector!=null&&!injector.waitFor(1800,TimeUnit.MILLISECONDS)){injector.destroy();if(!injector.waitFor(1000,TimeUnit.MILLISECONDS))injector.destroyForcibly();}}catch(Exception e){}
    int restore=0;try{Process dump=new ProcessBuilder("/system/bin/dumpsys","audio").start();BufferedReader r=new BufferedReader(new InputStreamReader(dump.getInputStream()));String line;while((line=r.readLine())!=null)if(line.contains("mAudioModeOwner:")){if(line.contains("MODE_IN_CALL"))restore=2;else if(line.contains("MODE_IN_COMMUNICATION"))restore=3;else if(line.contains("MODE_RINGTONE"))restore=1;}}catch(Exception e){log("MODE_RESTORE_QUERY_ERROR "+e);}
    mode(restore);log("BRIDGE_STOPPED");synchronized(HfpAutoBridge.class){
     if(current==this){
      current=null;
      if(desiredAudioOn&&audioEpoch!=epoch){startupRetries=0;log("REPLAY_PENDING_ON old="+epoch+" new="+audioEpoch);startLatest();}
      else if(desiredAudioOn&&startupRetries<2){startupRetries++;log("RETRY_WHILE_AUDIO_ON attempt="+startupRetries);startLatest();}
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
   while((line=lines.readLine())!=null){log("MONITOR "+line);if(line.contains("FIXO_HFP_ON"))state(2);else if(line.contains("FIXO_HFP_OFF"))state(0);}
  }catch(Exception e){log("MONITOR_ERROR "+e);}state(0);SystemClock.sleep(3000);}},"hfp-monitor");monitor.start();
  log("READY native HFP monitor");monitor.join();
 }
}
