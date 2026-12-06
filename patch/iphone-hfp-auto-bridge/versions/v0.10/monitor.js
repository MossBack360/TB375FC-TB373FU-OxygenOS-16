const h=Process.getModuleByName('audio.primary.mediatek.so');
function emit(value){send(['frida:stdout',value+'\n']);}
let hfpAudioOn=false;
const modeAddress=h.getExportByName('_ZN7android17AudioALSAHardware7setModeEi');
const setMode=new NativeFunction(modeAddress,'int',['pointer','int']);
Interceptor.attach(modeAddress,{
 onEnter(args){const requested=args[1].toInt32();
  if(hfpAudioOn&&requested===2){args[1]=ptr(0);emit('HAL_MODE_COMPAT requested=2 effective=0 framework_unmodified');}
 }
});
Interceptor.attach(h.getExportByName('_ZN7android17AudioALSAHardware13setParametersERKNS_7String8E'),{
 onEnter(args){this.activated=false;this.hardware=args[0];try{const value=args[1].readPointer().readUtf8String();
  if(value.indexOf('hfp_enable=true')>=0 || value.indexOf('hfp_enable=1')>=0){hfpAudioOn=true;this.activated=true;emit('FIXO_HFP_ON');}
  if(value.indexOf('hfp_enable=false')>=0 || value.indexOf('hfp_enable=0')>=0){hfpAudioOn=false;emit('FIXO_HFP_OFF');}
  if(value.indexOf('hfp_')>=0)emit('PARAM '+value);
 }catch(e){emit('MONITOR_ERROR '+e);}},
 onLeave(){if(this.activated){const hardware=this.hardware;setImmediate(()=>{if(hfpAudioOn)emit('HAL_ONLY_NORMAL result='+setMode(hardware,0));});}}
});
emit('MONITOR_ARMED standard_framework_mode_trial');
