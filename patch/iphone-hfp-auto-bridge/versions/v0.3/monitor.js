const h=Process.getModuleByName('audio.primary.mediatek.so');
function emit(value){send(['frida:stdout',value+'\n']);}
Interceptor.attach(h.getExportByName('_ZN7android17AudioALSAHardware13setParametersERKNS_7String8E'),{
 onEnter(args){try{const value=args[1].readPointer().readUtf8String();
  if(value.indexOf('hfp_enable=true')>=0 || value.indexOf('hfp_enable=1')>=0)emit('FIXO_HFP_ON');
  if(value.indexOf('hfp_enable=false')>=0 || value.indexOf('hfp_enable=0')>=0)emit('FIXO_HFP_OFF');
  if(value.indexOf('hfp_')>=0)emit('PARAM '+value);
 }catch(e){emit('MONITOR_ERROR '+e);}}
});
emit('MONITOR_ARMED');
