public final class GainTest {
 static byte[] data(){return new byte[]{-1,127,0,-128,0,0};}
 static int sample(byte[] b,int p){return(short)((b[p]&255)|((b[p+1]&255)<<8));}
 public static void main(String[] args){
  byte[] b=data();HfpPcmGain.apply(b,6,0);for(byte v:b)if(v!=0)throw new AssertionError("mute");
  b=data();HfpPcmGain.apply(b,6,15);if(sample(b,0)!=32767||sample(b,2)!=-32768||sample(b,4)!=0)throw new AssertionError("full gain");
  int last=-1;for(int v=0;v<=15;v++){b=data();HfpPcmGain.apply(b,6,v);int now=sample(b,0);if(now<=last)throw new AssertionError("monotonic");last=now;}
  try{HfpPcmGain.apply(data(),5,8);throw new AssertionError("odd frame accepted");}catch(IllegalArgumentException ok){}
  System.out.println("GAIN_TEST_OK mute/full-scale/monotonic/frame-alignment");
 }
}
