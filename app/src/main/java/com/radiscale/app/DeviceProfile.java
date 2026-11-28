package com.radiscale.app;
import android.app.ActivityManager;
import android.content.Context;
import android.os.Build;
import android.media.MediaCodecInfo;
import android.media.MediaCodecList;
import java.util.Locale;
import java.util.Arrays;

/** Device-adaptive software settings and informational hardware codec checks. */
public final class DeviceProfile {
 public final String soc,abi,family;
 public final int cores;
 public final long ramMiB;
 public final boolean lowRam;
 public final String avc,hevc;
 public DeviceProfile(Context c){
  String chip=Build.VERSION.SDK_INT>=31?Build.SOC_MANUFACTURER+" "+Build.SOC_MODEL:"";
  soc=chip.trim().isEmpty()||chip.equalsIgnoreCase("unknown unknown")?Build.HARDWARE:chip;
  abi=Build.SUPPORTED_ABIS.length>0?Build.SUPPORTED_ABIS[0]:"unknown";
  String detected=PerformanceProfile.classify(chip+" "+Build.HARDWARE+" "+Build.BOARD);
  if(detected.equals("Generic / unknown")&&abi.contains("x86"))detected="Intel / x86";
  family=detected;
  cores=Runtime.getRuntime().availableProcessors();
  ActivityManager am=(ActivityManager)c.getSystemService(Context.ACTIVITY_SERVICE);
  ActivityManager.MemoryInfo m=new ActivityManager.MemoryInfo();am.getMemoryInfo(m);
  ramMiB=m.totalMem/(1024L*1024L);lowRam=am.isLowRamDevice();
  avc=codecInfo("video/avc");hevc=codecInfo("video/hevc");
 }
 public PerformanceProfile plan(int mode){return PerformanceProfile.choose(family,cores,ramMiB,lowRam,mode);}
 private static String codecInfo(String mime){
  try{
   String best="—";
   for(MediaCodecInfo info:new MediaCodecList(MediaCodecList.REGULAR_CODECS).getCodecInfos()){
    if(!info.isEncoder())continue;
    String n=info.getName().toLowerCase(Locale.ROOT);
    boolean hw=Build.VERSION.SDK_INT>=29?info.isHardwareAccelerated():!(n.startsWith("omx.google.")||n.startsWith("c2.android.")||n.startsWith("omx.ffmpeg."));
    if(!hw||!Arrays.asList(info.getSupportedTypes()).contains(mime))continue;
    MediaCodecInfo.VideoCapabilities cap=info.getCapabilitiesForType(mime).getVideoCapabilities();
    if(cap==null)continue;
    String value=info.getName();
    if(cap.areSizeAndRateSupported(1920,1080,60))return value+" · 1080p60";
    best=value;
   }
   return best;
  }catch(Throwable e){return "—";}
 }
 public String summary(int mode){PerformanceProfile p=plan(mode);return family+" · "+soc+"\n"+abi+" · "+cores+" CPU · "+ramMiB+" MiB\nFFmpeg: "+p.threads+"T / "+p.filterThreads+"F · "+p.preset+"\nMediaCodec AVC: "+avc+"\nMediaCodec HEVC: "+hevc;}
 public static boolean supportedAbi(){for(String abi:Build.SUPPORTED_ABIS)if(abi.equals("arm64-v8a")||abi.equals("x86_64"))return true;return false;}
}
