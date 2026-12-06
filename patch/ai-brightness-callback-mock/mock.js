import Java from 'frida-java-bridge';
let factory,M,R,api,m,calc,saved,done=false;
let phase='baseline',calcCount=0;
function inside(fn){Java.performNow(()=>{try{fn();}catch(e){send({type:'MOCK_ERROR',phase,error:String(e),stack:e.stack});restoreDirect();}});}
function snapshot(label){
 const lux=R.mCurrentStableLux.value;
 const base=m.getDefaultSplineNit(lux);
 const out=calc.call(m,base,base);
 send({type:'AI_MOCK_STATE',label,lux,baseNit:base,calculatedNit:out,actualNit:R.mCurrentNit.value,
  actualBrightness:R.mCurrentBrightness.value,offset:String(R.mCurrentModelPredictiveFeelingOffset.value),active:R.mMarvelsOneSidedBrightnessActive.value});
}
function restoreDirect(){
 if(!saved||done)return;
 try{
  R.mCurrentModelPredictiveFeelingOffset.value=saved.offset;
  R.mMarvelsOneSidedBrightnessActive.value=saved.active;
  m.updateBrightness();m.setLoggingEnabled(saved.logging);
  if(calc)calc.implementation=null;
  done=true;send({type:'AI_MOCK_RESTORED',offset:String(R.mCurrentModelPredictiveFeelingOffset.value),active:R.mMarvelsOneSidedBrightnessActive.value,logging:saved.logging});
 }catch(e){send({type:'AI_MOCK_RESTORE_ERROR',error:String(e)});}
}
inside(()=>{
 const name='com.android.server.display.feature.marvels.ORBrightnessMarvels';
 for(const loader of Java.enumerateClassLoadersSync()){
  try{const f=Java.ClassFactory.get(loader);f.use(name);factory=f;break;}catch(_){}
 }
 if(!factory)throw Error('class loader not found');
 M=factory.use(name);R=factory.use('com.android.server.display.feature.marvels.module.ORBrightnessMarvelsDataRepository');
 m=M.getInstance();
 if(!m.mIsInitSuccess.value||!m.mIsMarvelsFeatureOn.value||R.mCurrentBrightnessMode.value!==1||R.mCurrentScreenState.value!==1)throw Error('Model/auto/screen precondition failed');
 if(!m.isAccessibleOneSideScene())throw Error('App is excluded by the original scene gate');
 saved={offset:R.mCurrentModelPredictiveFeelingOffset.value,active:R.mMarvelsOneSidedBrightnessActive.value,logging:factory.use('com.android.server.display.feature.marvels.utils.MarvelsLog').sIsLogOn.value};
 if(saved.active||!Number.isNaN(saved.offset))throw Error('Existing real prediction active: do not replace it');
 api=Java.cast(m.mORBrightnessMarvelsApi.value,factory.use('com.android.server.display.feature.marvels.impl.ORBrightnessMarvelsApi'));
 calc=M.getMarvelsBrightness.overload('float','float');
 calc.implementation=function(dpc,temp){
  const result=calc.call(this,dpc,temp);
  if(calcCount++<35)send({type:'AI_REAL_PIPELINE',phase,dpcNit:dpc,inputNit:temp,resultNit:result});
  return result;
 };
 m.setLoggingEnabled(true);
 snapshot('baseline');
 phase='mock-positive';api.adjustBrightnessCallback(0,'0.05');
 setTimeout(()=>inside(()=>{
  snapshot('positive');phase='mock-negative';api.adjustBrightnessCallback(0,'-0.05');
 }),1000);
 setTimeout(()=>inside(()=>{
  snapshot('negative');phase='restore';api.adjustBrightnessCallback(5467,'0');
 }),2000);
 setTimeout(()=>inside(()=>{
  snapshot('restored');restoreDirect();send({type:'AI_MOCK_COMPLETE',observedCalls:calcCount});
 }),3200);
 setTimeout(()=>inside(()=>restoreDirect()),5000);
});
