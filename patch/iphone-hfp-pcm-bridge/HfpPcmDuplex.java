import android.media.AudioAttributes;
import android.media.AudioFormat;
import android.media.AudioTrack;
import android.media.AudioRecord;
import android.media.MediaRecorder;
import java.net.ServerSocket;
import java.net.Socket;
import java.net.InetAddress;
import java.io.InputStream;
import java.lang.reflect.Method;
import android.net.LocalServerSocket;
import android.net.LocalSocket;

public class HfpPcmDuplex {
    private static int mode(int value) throws Exception {
        Class<?> cls=Class.forName("android.media.AudioSystem");
        Method m=cls.getDeclaredMethod("setPhoneState",int.class,int.class);
        m.setAccessible(true);
        return (Integer)m.invoke(null,value,1000);
    }
    public static void main(String[] args) throws Exception {
        if(args.length>0 && args[0].equals("mode")){
            System.out.println("MODE_RESULT="+mode(Integer.parseInt(args[1])));return;
        }
        AudioTrack track=null;
        try(LocalServerSocket server=new LocalServerSocket("fixo_hfp_pcm")){
            System.out.println("READY unix:fixo_hfp_pcm");
            try(LocalSocket socket=server.accept()){
                socket.setSoTimeout(5000);
                int size=AudioTrack.getMinBufferSize(16000,AudioFormat.CHANNEL_OUT_MONO,AudioFormat.ENCODING_PCM_16BIT);
                track=new AudioTrack.Builder().setAudioAttributes(new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA).setContentType(AudioAttributes.CONTENT_TYPE_SPEECH).build())
                    .setAudioFormat(new AudioFormat.Builder().setSampleRate(16000).setChannelMask(AudioFormat.CHANNEL_OUT_MONO).setEncoding(AudioFormat.ENCODING_PCM_16BIT).build())
                    .setBufferSizeInBytes(Math.max(size,6400)).setTransferMode(AudioTrack.MODE_STREAM).build();
                track.setVolume(0.35f);track.play();
                AudioRecord mic=new AudioRecord.Builder().setAudioSource(MediaRecorder.AudioSource.MIC)
                    .setAudioFormat(new AudioFormat.Builder().setSampleRate(16000).setChannelMask(AudioFormat.CHANNEL_IN_MONO).setEncoding(AudioFormat.ENCODING_PCM_16BIT).build())
                    .setBufferSizeInBytes(6400).build();
                System.out.println("MIC_STATE="+mic.getState());
                mic.startRecording();
                Thread uplink=new Thread(()->{
                    byte[] data=new byte[480];long sent=0;
                    try{java.io.OutputStream out=socket.getOutputStream();long limit=System.currentTimeMillis()+18000;
                        while(System.currentTimeMillis()<limit){int count=mic.read(data,0,data.length);if(count<=0)break;out.write(data,0,count);sent+=count;java.util.Arrays.fill(data,(byte)0);}
                    }catch(Exception ex){System.out.println("MIC_STOP="+ex.getClass().getSimpleName());}
                    finally{try{mic.stop();mic.release();}catch(Exception ignored){}System.out.println("MIC_BYTES="+sent);}
                },"hfp-mic");
                uplink.setDaemon(true);uplink.start();
                byte[] buffer=new byte[1920];long total=0;int n;
                InputStream input=socket.getInputStream();
                long deadline=System.currentTimeMillis()+20000;
                while(System.currentTimeMillis()<deadline && (n=input.read(buffer))>0){
                    int offset=0;
                    while(offset<n){int written=track.write(buffer,offset,n-offset);if(written<=0)throw new IllegalStateException("write="+written);offset+=written;}
                    total+=n;java.util.Arrays.fill(buffer,(byte)0);
                }
                System.out.println("PLAYED_BYTES="+total);
            }
        }finally{if(track!=null){track.stop();track.release();}}
    }
}
