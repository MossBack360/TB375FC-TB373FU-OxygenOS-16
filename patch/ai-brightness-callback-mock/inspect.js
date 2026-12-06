import Java from 'frida-java-bridge';
Java.performNow(() => {
 try {
  const name='com.android.server.display.feature.marvels.ORBrightnessMarvels';
  let factory=null;
  for(const loader of Java.enumerateClassLoadersSync()){
   try{const f=Java.ClassFactory.get(loader);f.use(name);factory=f;break;}catch(_){}
  }
  if(factory===null)throw Error('Marvels class loader not found');
  const C=factory.use(name),m=C.getInstance();
  const R=factory.use('com.android.server.display.feature.marvels.module.ORBrightnessMarvelsDataRepository');
  send({type:'AI_MOCK_INSPECT',init:m.mIsInitSuccess.value,feature:m.mIsMarvelsFeatureOn.value,
   apiPresent:m.mORBrightnessMarvelsApi.value!==null,mode:R.mCurrentBrightnessMode.value,
   screen:R.mCurrentScreenState.value,lux:R.mCurrentStableLux.value,nit:R.mCurrentNit.value,
   app:R.mCurrentAppName.value,offset:String(R.mCurrentModelPredictiveFeelingOffset.value),
   active:R.mMarvelsOneSidedBrightnessActive.value,primary:m.mPrimaryDisplayModel.value!==null,
   annoyed:m.isAnnoyedSystemUser(),systemUser:R.mIsSystemUser.value,accessible:m.isAccessibleOneSideScene(),handlerPresent:m.mMarvelsHandler.value!==null,logging:factory.use('com.android.server.display.feature.marvels.utils.MarvelsLog').sIsLogOn.value});
 }catch(e){send({type:'AI_MOCK_ERROR',error:String(e),stack:e.stack});}
});
