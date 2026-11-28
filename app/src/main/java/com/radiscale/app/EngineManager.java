package com.radiscale.app;

import android.content.Context;
import android.content.SharedPreferences;
import android.content.pm.PackageInfo;
import android.os.Build;
import com.arthenica.ffmpegkit.*;

public final class EngineManager {
 private EngineManager(){}
 public static String installStamp(Context context)throws Exception{
  PackageInfo p=context.getPackageManager().getPackageInfo(context.getPackageName(),0);
  return p.versionName+":"+p.lastUpdateTime+":"+Build.FINGERPRINT+":"+Build.SUPPORTED_ABIS[0];
 }
 public static String apkUrl(Context context)throws Exception{
  String version=context.getPackageManager().getPackageInfo(context.getPackageName(),0).versionName;
  return EngineRepairPolicy.apkUrl(version);
 }
 public static String verify(Context context,SharedPreferences prefs)throws Exception{
  if(!DeviceProfile.supportedAbi())throw new UnsupportedOperationException("Unsupported CPU architecture");
  String stamp=installStamp(context);
  // Do not trust a stored flag on rooted or modified Android systems.
  String ffmpeg=ffmpeg("-version");
  FFprobeSession probe=FFprobeKit.executeWithArguments(new String[]{"-version"});
  if(!ReturnCode.isSuccess(probe.getReturnCode())||probe.getOutput()==null||!probe.getOutput().contains("ffprobe version"))throw new IllegalStateException("FFprobe not available");
  if(!ffmpeg.contains("ffmpeg version"))throw new IllegalStateException("FFmpeg version check failed");
  if(!stamp.equals(prefs.getString("engine_verified_v2",""))){
   String filters=ffmpeg("-filters"),encoders=ffmpeg("-encoders");
   for(String f:new String[]{"scale","setsar","minterpolate","unsharp","eq","afftdn","loudnorm","alimiter"})if(!hasTool(filters,f))throw new IllegalStateException("Missing filter: "+f);
   for(String e:new String[]{"libx264","libx265","aac"})if(!hasTool(encoders,e))throw new IllegalStateException("Missing encoder: "+e);
   FFmpegSession smoke=FFmpegKit.executeWithArguments(new String[]{"-hide_banner","-v","error","-f","lavfi","-i","color=size=64x64:rate=30","-frames:v","2","-threads","1","-c:v","libx264","-f","null","-"});
   if(!ReturnCode.isSuccess(smoke.getReturnCode()))throw new IllegalStateException("Video encoder self-test failed");
   prefs.edit().putString("engine_verified_v2",stamp).apply();
  }
  return FFmpegKitConfig.getFFmpegVersion();
 }
 private static String ffmpeg(String arg){
  FFmpegSession s=FFmpegKit.executeWithArguments(new String[]{"-hide_banner",arg});
  if(!ReturnCode.isSuccess(s.getReturnCode())||s.getOutput()==null)throw new IllegalStateException("FFmpeg check failed: "+arg);
  return s.getOutput();
 }
 private static boolean hasTool(String list,String name){
  return java.util.regex.Pattern.compile("(?m)^\\s*\\S+\\s+"+java.util.regex.Pattern.quote(name)+"\\s").matcher(list).find();
 }
}
