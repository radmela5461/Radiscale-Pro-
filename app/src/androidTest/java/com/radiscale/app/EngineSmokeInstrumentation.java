package com.radiscale.app;
import android.app.Instrumentation;
import android.app.Activity;
import android.os.Bundle;
import android.content.Context;
import android.content.Intent;
import android.widget.Button;
public class EngineSmokeInstrumentation extends Instrumentation {
 @Override public void onCreate(Bundle args){super.onCreate(args);start();}
 private void check(boolean ok,String message){if(!ok)throw new AssertionError(message);}
 private void select(ChoiceBar bar,int index,String label){
  Button button=(Button)bar.getChildAt(index);
  check(button.performClick(),"Click failed: "+label);
  check(bar.getSelectedItemPosition()==index,"Selection failed: "+label);
  for(int i=0;i<bar.getChildCount();i++)check(bar.getChildAt(i).isSelected()==(i==index),"Highlight failed: "+label);
 }
 @Override public void onStart(){
  Bundle result=new Bundle();MainActivity activity=null;
  try{
   Context c=getTargetContext();EngineManager.Capabilities cap=EngineManager.verify(c,c.getSharedPreferences("ci_smoke",0));check(cap.motion,"minterpolate unavailable in Android runtime");
   c.getSharedPreferences("settings",0).edit().putBoolean("media_requested",true).putBoolean("initialized",true).apply();
   Intent launch=new Intent(c,MainActivity.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
   activity=(MainActivity)startActivitySync(launch);waitForIdleSync();
   final MainActivity a=activity;
   java.util.concurrent.atomic.AtomicReference<Throwable> uiError=new java.util.concurrent.atomic.AtomicReference<>();
   runOnMainSync(()->{try{
    ChoiceBar[] groups={a.res,a.fps,a.codec,a.profile,a.audioRate};
    String[] keys={"resolution","fps","codec","profile","audioRate"};
    for(int g=0;g<groups.length;g++){ChoiceBar group=groups[g];for(int i=0;i<group.getChildCount();i++){select(group,i,keys[g]);check(a.prefs.getInt(keys[g],-1)==i,"Preference not saved: "+keys[g]);}}
    select(a.res,3,"4K");select(a.fps,2,"120 FPS");select(a.codec,1,"HEVC");select(a.profile,2,"AMOLED");select(a.audioRate,1,"256k");
    check(a.fpsRing.value.equals("120"),"FPS ring did not update");
    a.selected.clear();a.selected.add("content://com.radiscale.test/sample");
    Intent request=a.buildRenderIntent(50);
    check(request.getIntExtra("res",-1)==3,"Wrong resolution in render intent");
    check(request.getIntExtra("fps",-1)==120,"Wrong FPS in render intent");
    check(request.getBooleanExtra("hevc",false),"Wrong codec in render intent");
    check(request.getIntExtra("color",-1)==2,"Wrong color in render intent");
    check("256k".equals(request.getStringExtra("audioRate")),"Wrong audio bitrate in render intent");
    a.selected.clear();
   }catch(Throwable t){uiError.set(t);}});
   if(uiError.get()!=null)throw new AssertionError("UI control smoke test failed",uiError.get());
   result.putString("stream","\nRADISCALE_SMOKE_OK FFmpeg "+cap.version+" motion="+cap.motion+" hevc="+cap.hevc+" audio="+cap.audio+" hdr="+cap.hdr+"\nRADISCALE_CHOICES_OK five groups, highlight, persistence, FPS ring and render intent\n");
   finish(Activity.RESULT_OK,result);
  }catch(Throwable t){result.putString("stream","\nRADISCALE_SMOKE_FAILED "+t+"\n"+android.util.Log.getStackTraceString(t));finish(Activity.RESULT_CANCELED,result);}
 }
}
