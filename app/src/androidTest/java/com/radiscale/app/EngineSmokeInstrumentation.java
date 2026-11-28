package com.radiscale.app;
import android.app.Instrumentation;
import android.app.Activity;
import android.os.Bundle;
import android.content.Context;
public class EngineSmokeInstrumentation extends Instrumentation {
 @Override public void onCreate(Bundle args){super.onCreate(args);start();}
 @Override public void onStart(){Bundle result=new Bundle();try{Context c=getTargetContext();EngineManager.Capabilities cap=EngineManager.verify(c,c.getSharedPreferences("ci_smoke",0));if(!cap.motion)throw new AssertionError("minterpolate unavailable in Android runtime");result.putString("stream","\nRADISCALE_SMOKE_OK FFmpeg "+cap.version+" motion="+cap.motion+" hevc="+cap.hevc+" audio="+cap.audio+" hdr="+cap.hdr+"\n");finish(Activity.RESULT_OK,result);}catch(Throwable t){result.putString("stream","\nRADISCALE_SMOKE_FAILED "+t+"\n"+android.util.Log.getStackTraceString(t));finish(Activity.RESULT_CANCELED,result);}}
}
