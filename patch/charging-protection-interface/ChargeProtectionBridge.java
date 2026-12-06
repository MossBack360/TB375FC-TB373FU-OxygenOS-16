import android.content.*;
import android.database.ContentObserver;
import android.os.*;
import android.provider.Settings;
import java.io.*;
import java.lang.reflect.Method;
import java.nio.channels.FileLock;

public final class ChargeProtectionBridge {
 static final File NODE=new File("/sys/class/wt-battery/charging_enabled");
 static ContentObserver keptObserver;static BroadcastReceiver keptReceiver;static File ownership;static Context context;static Handler handler;static boolean owned;static int plugged;static boolean quitting;
 static void log(String s){System.out.println(SystemClock.elapsedRealtime()+" "+s);}
 static java.util.Map<String,Integer> values=new java.util.HashMap<>();
 static int setting(String key){Integer v=values.get(key);return v==null?0:v;}
 static void loadSettings(){
  values.clear();
  try{java.lang.Process p=new ProcessBuilder("/system/bin/settings","--user","0","list","system").start();try(BufferedReader r=new BufferedReader(new InputStreamReader(p.getInputStream()))){String s;while((s=r.readLine())!=null){int i=s.indexOf('=');if(i<0)continue;String k=s.substring(0,i);if(k.equals("smart_charge_protection_switch_state")||k.equals("smart_charge_protection_status")||k.equals("charge_protection_current_state")||k.equals("regular_charge_protection_switch_state")||k.equals("regular_charge_protection_status"))try{values.put(k,Integer.parseInt(s.substring(i+1)));}catch(NumberFormatException ignored){}}}if(p.waitFor()!=0)log("SETTINGS_COMMAND_ERROR");}
  catch(Exception error){log("SETTINGS_ERROR "+error);}
 }

 static int read()throws IOException{try(BufferedReader r=new BufferedReader(new FileReader(NODE))){String s=r.readLine().trim();if(!s.equals("0")&&!s.equals("1"))throw new IOException("Unexpected node "+s);return Integer.parseInt(s);}}
 static void write(int value)throws IOException{try(FileOutputStream out=new FileOutputStream(NODE)){out.write((value+"\n").getBytes("UTF-8"));}if(read()!=value)throw new IOException("Node readback mismatch");}
 static synchronized void resume(){if(!owned)return;try{write(1);owned=false;ownership.delete();log("RESUME confirmed enabled=1");}catch(Exception e){log("RESUME_ERROR "+e);}}
 static synchronized void evaluate(){
  if(quitting)return;loadSettings();try(BufferedReader charger=new BufferedReader(new FileReader("/sys/class/power_supply/mtk-master-charger/online"))){plugged=Integer.parseInt(charger.readLine().trim());}catch(Exception ignored){}
  boolean smart=setting("smart_charge_protection_switch_state")==1 && (setting("smart_charge_protection_status")==1||setting("charge_protection_current_state")==1);
  boolean regular=setting("regular_charge_protection_switch_state")==1 && setting("regular_charge_protection_status")==1;
  boolean stop=plugged!=0&&(smart||regular);
  if(!stop){resume();return;}
  if(owned)return;
  try{if(read()!=1){log("STOP skipped: already disabled by another owner");return;}write(0);owned=true;ownership.createNewFile();log("STOP confirmed enabled=0 smart="+smart+" regular="+regular);}catch(Exception e){log("STOP_ERROR "+e);}
 }
 static FileObserver watcher;
 public static void main(String[] args)throws Exception{
  RandomAccessFile lockFile=new RandomAccessFile(args[0]+"/worker.lock","rw");FileLock lock=lockFile.getChannel().tryLock();if(lock==null)return;
  Looper.prepareMainLooper();handler=new Handler(Looper.getMainLooper());
  ownership=new File(args[0],"owned-stop");if(ownership.exists()){if(read()==0)write(1);ownership.delete();log("Recovered prior worker-owned stop");}
  log("READY original="+read()+" file-events, no polling");
  Runnable refresh=()->evaluate();
  watcher=new FileObserver("/data/system/users/0",FileObserver.CLOSE_WRITE|FileObserver.MOVED_TO){
   public void onEvent(int event,String path){if("settings_system.xml".equals(path)){handler.removeCallbacks(refresh);handler.postDelayed(refresh,100);}}
  };
  watcher.startWatching();
  Runtime.getRuntime().addShutdownHook(new Thread(()->{quitting=true;resume();}));evaluate();Looper.loop();
 }
}
