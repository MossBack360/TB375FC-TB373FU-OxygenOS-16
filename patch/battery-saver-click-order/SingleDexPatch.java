import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import com.android.tools.smali.dexlib2.dexbacked.DexBackedDexFile;
import com.android.tools.smali.dexlib2.iface.ClassDef;
import com.android.tools.smali.dexlib2.writer.builder.DexBuilder;
import com.android.tools.smali.dexlib2.writer.io.FileDataStore;
import com.android.tools.smali.dexlib2.Opcodes;
import com.android.tools.smali.baksmali.BaksmaliOptions;
import com.android.tools.smali.baksmali.Adaptors.ClassDefinition;
import com.android.tools.smali.baksmali.formatter.BaksmaliWriter;
import com.android.tools.smali.smali.*;
import org.antlr.runtime.CommonTokenStream;
import org.antlr.runtime.tree.CommonTreeNodeStream;

public class SingleDexPatch {
    static DexBackedDexFile read(String p) throws Exception {
        return new DexBackedDexFile(Files.readAllBytes(Path.of(p)), 0);
    }
    static List<ClassDef> classes(DexBackedDexFile dex) {
        List<ClassDef> result=new ArrayList<>();
        for(int i=0;i<dex.classCount;i++) result.add((ClassDef)dex.classSection.get(i));
        return result;
    }
    static String render(ClassDef c) throws Exception {
        BaksmaliOptions options=new BaksmaliOptions();
        options.localsDirective=true; options.sequentialLabels=true; options.debugInfo=true;
        StringWriter out=new StringWriter();
        BaksmaliWriter writer=new BaksmaliWriter(out);
        new ClassDefinition(options,c).writeTo(writer); writer.flush();
        return out.toString();
    }
    static void assemble(String source,DexBuilder builder) throws Exception {
        try(InputStreamReader reader=new InputStreamReader(new ByteArrayInputStream(source.getBytes(StandardCharsets.UTF_8)),StandardCharsets.UTF_8)) {
            smaliFlexLexer lexer=new smaliFlexLexer(reader,29);
            CommonTokenStream tokens=new CommonTokenStream(lexer);
            smaliParser parser=new smaliParser(tokens);
            var result=parser.smali_file();
            if(parser.state.syntaxErrors!=0 || lexer.lexerErrors!=0) throw new IllegalStateException("Smali parse failed");
            CommonTreeNodeStream tree=new CommonTreeNodeStream(result.tree); tree.tokens=tokens;
            smaliTreeWalker walker=new smaliTreeWalker(tree);
            walker.opcodes=new Opcodes(29); walker.dexBuilder=builder; walker.smali_file();
            if(walker.state.syntaxErrors!=0) throw new IllegalStateException("Smali assembly failed");
        }
    }
    static String normalize(String smali) {
        // DEX writers may omit trailing static defaults; omitted and explicit zero
        // have the same VM initialization value. Do not normalize executable code.
        return smali.replaceAll("(?m)^(\\.field [^\\r\\n]+?) = (?:false|0x0|0x0L|null)$", "$1");
    }
    public static void main(String[] a) throws Exception {
        DexBackedDexFile original=read(a[1]); String target=a[2];
        if(a[0].equals("export")) {
            for(ClassDef c:classes(original)) if(c.getType().equals(target)) {
                Files.writeString(Path.of(a[3]),render(c)); return;
            }
            throw new IllegalArgumentException("Missing class "+target);
        }
        DexBuilder builder=new DexBuilder(original.opcodes);
        String replacement=Files.readString(Path.of(a[3])); int replaced=0;
        for(ClassDef c:classes(original)) {
            boolean match=c.getType().equals(target);
            assemble(match?replacement:render(c),builder);
            if(match) replaced++;
        }
        if(replaced!=1) throw new IllegalStateException("Expected exactly one replacement");
        Path output=Path.of(a[4]); if(Files.exists(output)) throw new IllegalStateException("Output exists");
        builder.writeTo(new FileDataStore(output.toFile()));
        Map<String,String> before=new TreeMap<>(),after=new TreeMap<>();
        for(ClassDef c:classes(original)) before.put(c.getType(),render(c));
        for(ClassDef c:classes(read(a[4]))) after.put(c.getType(),render(c));
        if(!before.keySet().equals(after.keySet())) throw new IllegalStateException("Class set changed");
        List<String> changed=new ArrayList<>();
        for(String type:before.keySet()) if(!normalize(before.get(type)).equals(normalize(after.get(type)))) changed.add(type);
        if(!changed.equals(List.of(target))) throw new IllegalStateException("Unexpected changes: "+changed);
        System.out.println("PASS: "+before.size()+" classes, only changed "+target);
    }
}
