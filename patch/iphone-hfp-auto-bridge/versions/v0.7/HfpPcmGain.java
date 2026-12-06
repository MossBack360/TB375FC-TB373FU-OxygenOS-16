public final class HfpPcmGain {
 public static void apply(byte[] pcm,int length,int volume){
  if(length<0||length>pcm.length||(length&1)!=0)throw new IllegalArgumentException("PCM frame alignment");
  int scale=Math.max(0,Math.min(15,volume))*35;
  for(int i=0;i<length;i+=2){int sample=(short)((pcm[i]&255)|((pcm[i+1]&255)<<8));int v=sample*scale/1500;pcm[i]=(byte)v;pcm[i+1]=(byte)(v>>8);}
 }
}
