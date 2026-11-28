package com.radiscale.app;
import android.content.Context;
import android.content.SharedPreferences;
import android.content.pm.PackageInfo;
import android.os.Build;
import java.io.File;
import java.util.ArrayList;
import java.util.Arrays;
import com.arthenica.ffmpegkit.*;

public final class EngineManager {
 private EngineManager(){}
 public static String installStamp(Context context)throws Exception{
  PackageInfo p=context.getPackageManager().getPackageInfo(context.getPackageName(),0);
  return p.versionName+":"+p.lastUpdateTime+":"+Build.FINGERPRINT+":"+Build.SUPPORTED_ABIS[0];
 }
 public static String apkUrl(Context context)throws Exception{return EngineRepairPolicy.apkUrl(context.getPackageManager().getPackageInfo(context.getPackageName(),0).versionName);}
 public static final class Capabilities {
  public final String version;public final boolean motion,sharp,color,audio,hevc,hdr;
  Capabilities(String v,boolean m,boolean s,boolean c,boolean a,boolean h,boolean z){version=v;motion=m;sharp=s;color=c;audio=a;hevc=h;hdr=z;}
 }
 public static Capabilities verify(Context context,SharedPreferences prefs)throws Exception{
  if(!DeviceProfile.supportedAbi())throw new UnsupportedOperationException("Unsupported CPU architecture");
  String stamp=installStamp(context);
  // Verify native execution using exit codes, not a banner or log formatting.
  FFmpegSession versionCheck=FFmpegKit.executeWithArguments(new String[]{"-version"});
  FFprobeSession probeCheck=FFprobeKit.executeWithArguments(new String[]{"-version"});
  if(!ReturnCode.isSuccess(versionCheck.getReturnCode())||!ReturnCode.isSuccess(probeCheck.getReturnCode()))throw new IllegalStateException("FFmpeg / FFprobe native startup failed");
  String version=FFmpegKitConfig.getFFmpegVersion();
  if(stamp.equals(prefs.getString("engine_verified_v3","")))return new Capabilities(version,prefs.getBoolean("cap_motion",false),prefs.getBoolean("cap_sharp",false),prefs.getBoolean("cap_color",false),prefs.getBoolean("cap_audio",false),prefs.getBoolean("cap_hevc",false),prefs.getBoolean("cap_hdr",false));
  File sample=File.createTempFile("radiscale-smoke-",".mp4",context.getCacheDir());
  try{
   FFmpegSession core=run("-y","-f","lavfi","-i","color=c=black:s=64x64:r=30:d=0.5","-f","lavfi","-i","anullsrc=r=48000:cl=stereo","-t","0.5","-vf","scale=64:64,setsar=1,fps=60","-c:v","libx264","-threads","1","-preset","ultrafast","-pix_fmt","yuv420p","-c:a","aac",sample.getPath());
   if(!ok(core)||sample.length()==0)throw new IllegalStateException("Core encoding test: "+tail(core.getOutput()));
   FFprobeSession p=FFprobeKit.executeWithArguments(new String[]{"-v","error","-select_streams","v:0","-show_entries","stream=width,height","-of","csv=p=0",sample.getPath()});
   if(!ReturnCode.isSuccess(p.getReturnCode()))throw new IllegalStateException("FFprobe sample test failed: "+tail(p.getOutput()));
   boolean motion=videoTest("minterpolate=fps=60","libx264");
   boolean sharp=videoTest("unsharp=5:5:1.0:5:5:0.0","libx264");
   boolean color=videoTest("eq=contrast=1.05:saturation=1.08","libx264");
   boolean hevc=videoTest("scale=64:64","libx265");
   boolean audio=ok(run("-f","lavfi","-i","anullsrc=r=48000:cl=stereo","-t","0.5","-af","afftdn,loudnorm=I=-16:TP=-1.5:LRA=11,alimiter=limit=0.95","-c:a","aac","-f","null","-"));
   boolean hdr=hevc&&videoTest("format=yuv420p,zscale=pin=709:tin=709:min=709:p=2020:t=linear:m=gbr:npl=100,format=gbrpf32le,zscale=p=2020:t=smpte2084:m=2020_ncl:r=limited:npl=100,format=yuv420p10le","libx265");
   prefs.edit().putString("engine_verified_v3",stamp).putBoolean("cap_motion",motion).putBoolean("cap_sharp",sharp).putBoolean("cap_color",color).putBoolean("cap_audio",audio).putBoolean("cap_hevc",hevc).putBoolean("cap_hdr",hdr).apply();
   return new Capabilities(version,motion,sharp,color,audio,hevc,hdr);
  }finally{sample.delete();}
 }
 private static boolean videoTest(String filter,String encoder){
  ArrayList<String> args=new ArrayList<>(Arrays.asList("-f","lavfi","-i","color=c=black:s=64x64:r=30:d=0.6","-vf",filter,"-filter_threads","1","-c:v",encoder,"-threads","1","-preset","ultrafast"));
  if(encoder.equals("libx265"))args.addAll(Arrays.asList("-x265-params","pools=1:frame-threads=1"));
  args.addAll(Arrays.asList("-f","null","-"));
  return ok(run(args.toArray(new String[0])));
 }
 private static FFmpegSession run(String... args){ArrayList<String> command=new ArrayList<>(Arrays.asList("-hide_banner","-v","error","-nostdin"));command.addAll(Arrays.asList(args));return FFmpegKit.executeWithArguments(command.toArray(new String[0]));}
 private static boolean ok(FFmpegSession s){return ReturnCode.isSuccess(s.getReturnCode());}
 public static String tail(String logs){if(logs==null||logs.trim().isEmpty())return "No FFmpeg diagnostic";String s=logs.trim();return s.substring(Math.max(0,s.length()-800));}
}
