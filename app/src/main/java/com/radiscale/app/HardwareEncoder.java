package com.radiscale.app;

import android.content.Context;
import android.content.SharedPreferences;
import android.os.Build;
import java.io.File;
import java.util.ArrayList;
import java.util.Arrays;
import com.arthenica.ffmpegkit.*;

/** Hardware encoding is optional; verify a real session instead of assuming SoC support. */
public final class HardwareEncoder {
 private HardwareEncoder(){}
 public static String name(boolean hevc){return hevc?"hevc_mediacodec":"h264_mediacodec";}
 public static boolean verify(Context c,boolean hevc){
  File f=null;
  try{
   f=File.createTempFile("rs-hardware-",".mp4",c.getCacheDir());
   FFmpegSession s=FFmpegKit.executeWithArguments(new String[]{"-hide_banner","-v","error","-y","-f","lavfi","-i","color=s=320x240:r=30:d=0.3","-frames:v","4","-an","-c:v",name(hevc),"-pix_fmt","nv12","-b:v","2M",f.getPath()});
   if(!ReturnCode.isSuccess(s.getReturnCode())||f.length()==0)return false;
   FFprobeSession p=FFprobeKit.executeWithArguments(new String[]{"-v","error","-select_streams","v:0","-show_entries","stream=codec_name","-of","default=nw=1",f.getPath()});
   return ReturnCode.isSuccess(p.getReturnCode())&&p.getOutput()!=null&&p.getOutput().contains("codec_name="+(hevc?"hevc":"h264"));
  }catch(Throwable t){return false;}finally{if(f!=null)f.delete();}
 }
 public static boolean supported(Context c,boolean hevc){
  SharedPreferences p=c.getSharedPreferences("settings",0);
  try{
   String stamp=EngineManager.installStamp(c)+":"+hevc;
   String key=hevc?"hw_hevc":"hw_avc";
   if(stamp.equals(p.getString(key+"_stamp","")))return p.getBoolean(key,false);
   boolean result=verify(c,hevc);
   p.edit().putString(key+"_stamp",stamp).putBoolean(key,result).apply();return result;
  }catch(Exception e){return false;}
 }
}
