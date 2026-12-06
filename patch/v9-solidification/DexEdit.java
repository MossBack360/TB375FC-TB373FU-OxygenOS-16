import java.io.*;
import java.nio.file.*;
import com.android.tools.smali.dexlib2.dexbacked.DexBackedDexFile;
import com.android.tools.smali.dexlib2.writer.builder.DexBuilder;
import com.android.tools.smali.dexlib2.writer.io.FileDataStore;
import com.android.tools.smali.dexlib2.Opcodes;
import brut.androlib.smali.SmaliDecoder;
import brut.androlib.smali.SmaliBuilder;
public class DexEdit {
 public static void main(String[] a) throws Exception {
  if(a[0].equals("decode")) {
   new SmaliDecoder(new File(a[3]),true).decodeFile(new DexBackedDexFile(Files.readAllBytes(Path.of(a[1])),0),new File(a[2]));
  } else {
   DexBuilder out=new DexBuilder(new DexBackedDexFile(Files.readAllBytes(Path.of(a[3])),0).opcodes); SmaliBuilder b=new SmaliBuilder(36);
   try(var files=Files.walk(Path.of(a[1]))) {
    for(Path p:files.filter(p->p.toString().endsWith(".smali")).sorted().toList())
     if(!b.buildFile(p.toFile(),out))throw new RuntimeException("Failed "+p);
   }
   out.writeTo(new FileDataStore(new File(a[2])));
  }
 }
}
