package com.radiscale.app;
import android.app.*;import android.os.*;import android.content.*;import android.net.Uri;import android.provider.MediaStore;import android.media.MediaMetadataRetriever;import java.io.*;import java.util.*;
import com.arthenica.ffmpegkit.*;

public class RenderService extends Service {
 public static volatile boolean busy=false, cancelled=false;
 public static volatile String state="", detail="";
 public static volatile int progress=0;
 public static volatile long sessionId=-1;
 private NotificationManager nm;
 private PowerManager.WakeLock lock;
 public static void cancel(){cancelled=true;long id=sessionId;if(id>=0)FFmpegKit.cancel(id);}
 @Override public IBinder onBind(Intent i){return null;}
 Notification notification(String text){Intent open=new Intent(this,MainActivity.class);return new Notification.Builder(this,"render").setContentTitle("Radiscale Pro").setContentText(text).setSmallIcon(android.R.drawable.ic_menu_upload).setOnlyAlertOnce(true).setOngoing(busy).setProgress(100,progress,false).setContentIntent(PendingIntent.getActivity(this,0,open,PendingIntent.FLAG_IMMUTABLE|PendingIntent.FLAG_UPDATE_CURRENT)).build();}
 void update(String key,String message,int percent){state=key;detail=message;progress=percent;nm.notify(42,notification(MainActivity.translate(key,getSharedPreferences("settings",0).getString("lang","tr"))+" "+message));}
 @Override public int onStartCommand(Intent i,int flags,int startId){
  if(busy)return START_NOT_STICKY;
  if(i==null){stopSelf();return START_NOT_STICKY;}
  busy=true;cancelled=false;progress=0;state="İşleniyor";detail="";
  nm=getSystemService(NotificationManager.class);nm.createNotificationChannel(new NotificationChannel("render","Radiscale",NotificationManager.IMPORTANCE_LOW));startForeground(42,notification("Radiscale"));
  lock=getSystemService(PowerManager.class).newWakeLock(PowerManager.PARTIAL_WAKE_LOCK,"radiscale:render");lock.acquire(6*60*60*1000L);
  new Thread(()->{int ok=0,failed=0;try{
    ArrayList<String> sources=i.getStringArrayListExtra("sources");if(sources==null||sources.isEmpty())throw new IOException("No source");
    for(String source:sources){if(cancelled)break;try{render(Uri.parse(source),i,ok+failed+1,sources.size());ok++;}catch(Exception e){if(cancelled)break;failed++;update("Hata",e.getMessage()==null?e.toString():e.getMessage(),progress);}}
    update(cancelled?"İptal edildi":failed==0?"Kaydedildi":"Hata",ok+" / "+sources.size()+" · DCIM/radiscale"+(failed>0?" · "+failed+" failed · "+detail:""),cancelled?progress:100);
  }catch(Throwable e){update("Hata",e.toString(),progress);}finally{sessionId=-1;busy=false;if(lock!=null&&lock.isHeld())lock.release();stopForeground(STOP_FOREGROUND_DETACH);nm.notify(42,notification(MainActivity.translate(state,getSharedPreferences("settings",0).getString("lang","tr"))+" "+detail));stopSelf();}}).start();
  return START_NOT_STICKY;
 }
 void copy(InputStream s,OutputStream o)throws IOException{if(s==null||o==null)throw new IOException("Stream unavailable");byte[] b=new byte[262144];int n;while((n=s.read(b))!=-1){if(cancelled)throw new IOException("Cancelled");o.write(b,0,n);}}
 void saveLegacy(File out,String filename)throws IOException{File folder=new File(Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_DCIM),"radiscale");if(!folder.isDirectory()&&!folder.mkdirs())throw new IOException("Cannot create DCIM/radiscale");File target=new File(folder,filename),pending=File.createTempFile(".radiscale-",".tmp",folder);try{try(InputStream s=new FileInputStream(out);OutputStream o=new FileOutputStream(pending)){copy(s,o);}if(cancelled||!pending.renameTo(target))throw new IOException("Cannot save output");android.media.MediaScannerConnection.scanFile(this,new String[]{target.getPath()},new String[]{"video/mp4"},null);}finally{pending.delete();}}
 void render(Uri uri,Intent i,int ordinal,int total)throws Exception{
  File in=null,out=null;Uri dest=null;try{
   update("İşleniyor",ordinal+" / "+total,0);in=File.createTempFile("rs-input-",".video",getCacheDir());out=File.createTempFile("rs-output-",".mp4",getCacheDir());
   try(InputStream s=getContentResolver().openInputStream(uri);OutputStream o=new FileOutputStream(in)){copy(s,o);}
   long duration=0;MediaMetadataRetriever m=new MediaMetadataRetriever();try{m.setDataSource(in.getPath());String d=m.extractMetadata(MediaMetadataRetriever.METADATA_KEY_DURATION);if(d!=null)duration=Long.parseLong(d);}finally{m.release();}
   final long millis=duration;int mb=i.getIntExtra("rate",15),r=i.getIntExtra("res",1),f=i.getIntExtra("fps",60),hdr=i.getIntExtra("hdr",0),color=i.getIntExtra("color",0);
   if(hdr!=4&&millis>0 && getCacheDir().getUsableSpace()<millis*(mb+1)*250L+64*1024*1024L)throw new IOException("Insufficient free storage for output estimate");
   FFprobeSession probe=FFprobeKit.executeWithArguments(new String[]{"-v","error","-select_streams","v:0","-show_entries","stream=color_transfer,color_primaries,color_space","-of","default=nw=1",in.getPath()});
   if(!ReturnCode.isSuccess(probe.getReturnCode()))throw new IOException("FFprobe failed");String meta=probe.getOutput();if(meta==null)meta="";
   boolean sourceHDR=meta.contains("smpte2084")||meta.contains("arib-std-b67");
   if(sourceHDR&&hdr!=4)throw new IOException("HDR source preservation / tone mapping not yet validated");
   if(hdr==2)throw new IOException("HDR10+ dynamic metadata not supported");
   if((hdr==1||hdr==3) && (meta.contains("bt2020")||meta.contains("smpte170m")||meta.contains("bt470")))throw new IOException("HDR10 experiment requires BT.709 SDR source");
   String vf=VideoFilters.sdr(r,Integer.toString(f),i.getBooleanExtra("sharp",true),color,i.getBooleanExtra("motion",true));
   boolean hdrConvert=hdr==1||hdr==3;String transfer=hdr==3?"arib-std-b67":"smpte2084";
   if(hdrConvert)vf+=",format=yuv420p,zscale=pin=709:tin=709:min=709:p=2020:t=linear:m=gbr:npl=100,format=gbrpf32le,zscale=p=2020:t="+transfer+":m=2020_ncl:r=limited:npl=100,format=yuv420p10le";
   boolean hardware=i.getBooleanExtra("hardware",false)&&hdr!=4;boolean hevc=hdrConvert||i.getBooleanExtra("hevc",false);String enc=hevc?"libx265":"libx264";
   if(hardware){if(hdr!=0)throw new IOException("HDR conversion requires CPU HEVC");if(!HardwareEncoder.supported(this,hevc))throw new IOException("MediaCodec encoder unavailable; select CPU or another codec");enc=HardwareEncoder.name(hevc);}
   DeviceProfile device=new DeviceProfile(this);PerformanceProfile plan=device.plan(i.getIntExtra("performance",0));
   if(hdr!=4&&r==4&&(device.lowRam||device.ramMiB<4096))throw new IOException("8K requires at least 4 GiB RAM; use a lower resolution");
   ArrayList<String> cmd=new ArrayList<>(Arrays.asList("-hide_banner","-y","-threads",Integer.toString(plan.threads),"-i",in.getPath(),"-map","0:v:0","-map","0:a:0?","-filter_threads",Integer.toString(plan.filterThreads),"-vf",vf,"-c:v",enc,"-threads",Integer.toString(plan.threads),"-b:v",mb+"M","-pix_fmt",hdrConvert?"yuv420p10le":hardware?"nv12":"yuv420p","-movflags","+faststart"));
   if(!hardware)cmd.addAll(Arrays.asList("-preset",plan.preset));
   if(enc.equals("libx265")&&!hdrConvert)cmd.addAll(Arrays.asList("-x265-params","pools="+plan.threads+":frame-threads="+Math.min(2,plan.threads)));if(hdrConvert)cmd.addAll(Arrays.asList("-color_primaries","bt2020","-color_trc",transfer,"-colorspace","bt2020nc","-color_range","tv","-x265-params","pools="+plan.threads+":frame-threads="+Math.min(2,plan.threads)+(hdr==1?":hdr10=1:repeat-headers=1":"")));
   String ar=i.getStringExtra("audioRate");if("copy".equals(ar))cmd.addAll(Arrays.asList("-c:a","copy"));else cmd.addAll(Arrays.asList("-c:a","aac","-b:a",ar==null?"320k":ar));
   if(i.getBooleanExtra("audio",false))cmd.addAll(Arrays.asList("-af","afftdn,loudnorm=I=-16:TP=-1.5:LRA=11,alimiter=limit=0.95"));
   if(hdr==4)cmd=new ArrayList<>(Arrays.asList("-hide_banner","-y","-i",in.getPath(),"-map","0:v:0","-map","0:a:0?","-c","copy","-movflags","+faststart"));
   final String engineLabel=hdr==4?"Stream copy":enc;
   update("İşleniyor",ordinal+" / "+total+" · "+engineLabel,0);
   cmd.add(out.getPath());if(cancelled)throw new IOException("Cancelled");
   java.util.concurrent.CountDownLatch done=new java.util.concurrent.CountDownLatch(1);java.util.concurrent.atomic.AtomicReference<FFmpegSession> result=new java.util.concurrent.atomic.AtomicReference<>();
   FFmpegSession job=FFmpegKit.executeWithArgumentsAsync(cmd.toArray(new String[0]),s->{result.set(s);done.countDown();},null,stats->{if(millis>0)update("İşleniyor",ordinal+" / "+total+" · "+engineLabel,(int)Math.min(99,100.0*stats.getTime()/millis));});sessionId=job.getSessionId();if(cancelled)FFmpegKit.cancel(sessionId);done.await();sessionId=-1;
   FFmpegSession completed=result.get();if(cancelled||completed==null||!ReturnCode.isSuccess(completed.getReturnCode())||out.length()==0)throw new IOException("FFmpeg failed or cancelled: "+(completed==null?"":completed.getReturnCode()+" · "+EngineManager.tail(completed.getOutput())));
   String filename=hdr==4?"Radiscale_Original_"+System.currentTimeMillis()+".mp4":"Radiscale_"+new String[]{"720P","1080P","2K","4K","8K"}[r]+"_"+f+"FPS_"+mb+"Mbps_"+System.currentTimeMillis()+".mp4";
   if(Build.VERSION.SDK_INT<29){saveLegacy(out,filename);return;}
   ContentValues cv=new ContentValues();cv.put(MediaStore.Video.Media.DISPLAY_NAME,filename);cv.put(MediaStore.Video.Media.MIME_TYPE,"video/mp4");cv.put(MediaStore.Video.Media.RELATIVE_PATH,"DCIM/radiscale");cv.put(MediaStore.Video.Media.IS_PENDING,1);dest=getContentResolver().insert(MediaStore.Video.Media.EXTERNAL_CONTENT_URI,cv);if(dest==null)throw new IOException("Cannot create output");
   try(InputStream s=new FileInputStream(out);OutputStream o=getContentResolver().openOutputStream(dest)){copy(s,o);}cv.clear();cv.put(MediaStore.Video.Media.IS_PENDING,0);getContentResolver().update(dest,cv,null,null);dest=null;
  }finally{if(dest!=null)getContentResolver().delete(dest,null,null);if(in!=null)in.delete();if(out!=null)out.delete();}
 }
}
