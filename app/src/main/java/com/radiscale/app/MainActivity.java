package com.radiscale.app;
import android.app.*;import android.os.*;import android.content.*;import android.net.Uri;import android.widget.*;import android.view.*;import java.util.*;import com.arthenica.ffmpegkit.*;
public class MainActivity extends Activity {
 LinearLayout panel;TextView status,selection;ProgressBar progress;Spinner res,fps,codec,profile,hdr,audioRate,performance;DeviceProfile device;TextView deviceInfo;SharedPreferences prefs;String lang,theme;volatile boolean ready=false;boolean checkingEngine=false,engineFailed=false;Button repairButton,startButton;TextView engineStatus,mediaStatus;ImageView thumbnail;DashboardStyle ui;DashboardStyle.Ring fpsRing,rateRing,progressRing;Switch motion;EngineManager.Capabilities caps;boolean permissionInFlight=false;EditText rate;CheckBox sharp,audio;ArrayList<String> selected=new ArrayList<>();Handler handler=new Handler(Looper.getMainLooper());
 TextView label(String s){TextView t=new TextView(this);t.setText(tr(s));t.setTextSize(14);t.setTextColor(ui.fg);t.setPadding(0,ui.dp(5),0,ui.dp(3));panel.addView(t);return t;}
 Spinner spinner(String... values){Spinner s=new Spinner(this);s.setAdapter(new ArrayAdapter<String>(this,android.R.layout.simple_spinner_dropdown_item,values));panel.addView(s);return s;}
 void button(String s,Runnable r){Button b=new Button(this);b.setText(tr(s));ui.button(b,s.equals("İşlemi başlat")||s.equals("Video seç"));panel.addView(b);b.setOnClickListener(v->r.run());}
 CheckBox check(String s){CheckBox b=new CheckBox(this);b.setText(tr(s));ui.tint(b);panel.addView(b);return b;}
 String tr(String key){return translate(key,lang);}
 static String translate(String key,String lang){String[] langs={"tr","en","ja","zh","ko","ru","de","ar","fr","it"};int i=Arrays.asList(langs).indexOf(lang);if(i<0)i=0;String[] a=translations.get(key);return a==null?key:a[i];}
 @Override public void onCreate(Bundle b){prefs=getSharedPreferences("settings",0);lang=prefs.getString("lang","tr");theme=prefs.getString("theme","amoled");boolean light=theme.equals("light")||(theme.equals("system")&&(getResources().getConfiguration().uiMode&48)==16);setTheme(light?R.style.RadiscaleLight:R.style.RadiscaleDark);super.onCreate(b);if(b!=null&&b.getStringArrayList("selected")!=null)selected=b.getStringArrayList("selected");device=new DeviceProfile(this);ui=new DashboardStyle(this,theme,light);if(b==null)restoreSelection();show();refreshMediaStatus();updateSelection();handler.post(()->requestMedia(false));initialize();}
 @Override protected void onSaveInstanceState(Bundle b){b.putStringArrayList("selected",selected);super.onSaveInstanceState(b);}
 @Override protected void onStart(){super.onStart();handler.post(tick);}
 @Override protected void onStop(){handler.removeCallbacks(tick);super.onStop();}
 String lastState="";
 final Runnable tick=new Runnable(){public void run(){if(RenderService.busy||!RenderService.state.equals(lastState)){lastState=RenderService.state;if(!lastState.isEmpty())status.setText(tr(RenderService.state)+" "+RenderService.detail);progress.setProgress(RenderService.progress);refreshRings();}refreshStartButton();handler.postDelayed(this,500);}};
 LinearLayout section(LinearLayout root,String title){LinearLayout l=new LinearLayout(this);l.setOrientation(1);ui.card(l);LinearLayout.LayoutParams p=new LinearLayout.LayoutParams(-1,-2);p.bottomMargin=ui.dp(12);root.addView(l,p);panel=l;TextView t=label(title);t.setTextColor(ui.accent);t.setTextSize(14);t.setTypeface(null,android.graphics.Typeface.BOLD);return l;}
 Spinner choices(String... values){
  Spinner hidden=new Spinner(this);hidden.setAdapter(new ArrayAdapter<String>(this,android.R.layout.simple_spinner_dropdown_item,values));hidden.setVisibility(View.GONE);panel.addView(hidden);
  LinearLayout row=new LinearLayout(this);row.setOrientation(0);panel.addView(row);Button[] buttons=new Button[values.length];
  for(int i=0;i<values.length;i++){final int index=i;Button b=new Button(this);b.setText(values[i]);ui.chip(b,i==0);LinearLayout.LayoutParams p=new LinearLayout.LayoutParams(0,-2,1);p.setMargins(ui.dp(2),ui.dp(3),ui.dp(2),ui.dp(3));row.addView(b,p);buttons[i]=b;b.setOnClickListener(v->hidden.setSelection(index));}
  hidden.setOnItemSelectedListener(new AdapterView.OnItemSelectedListener(){public void onItemSelected(AdapterView<?> p,View v,int index,long id){for(int i=0;i<buttons.length;i++){ui.chip(buttons[i],i==index);buttons[i].setSelected(i==index);}refreshRings();}public void onNothingSelected(AdapterView<?> p){}});
  return hidden;
 }
 void show(){
  ScrollView scroll=new ScrollView(this);LinearLayout root=new LinearLayout(this);root.setOrientation(1);root.setLayoutDirection(lang.equals("ar")?View.LAYOUT_DIRECTION_RTL:View.LAYOUT_DIRECTION_LTR);root.setBackgroundColor(ui.bg);scroll.setBackgroundColor(ui.bg);root.setPadding(ui.dp(14),ui.dp(14),ui.dp(14),ui.dp(24));scroll.addView(root);setContentView(scroll);panel=root;
  LinearLayout header=new LinearLayout(this);header.setGravity(Gravity.CENTER_VERTICAL);ImageView logo=new ImageView(this);logo.setImageResource(R.drawable.radiscale_logo);header.addView(logo,new LinearLayout.LayoutParams(ui.dp(54),ui.dp(54)));LinearLayout brand=new LinearLayout(this);brand.setOrientation(1);brand.setPadding(ui.dp(10),0,0,0);header.addView(brand,new LinearLayout.LayoutParams(0,-2,1));TextView word=new TextView(this);word.setText("Radiscale Pro");word.setTextSize(25);word.setTextColor(ui.fg);word.setTypeface(null,android.graphics.Typeface.BOLD);brand.addView(word);TextView version=new TextView(this);version.setText("UNIVERSAL EDITION · v0.7.0");version.setTextColor(ui.accent);version.setTextSize(10);brand.addView(version);Button settings=new Button(this);settings.setText("⚙");settings.setContentDescription(tr("Ayarlar"));ui.chip(settings,false);header.addView(settings,new LinearLayout.LayoutParams(ui.dp(48),ui.dp(48)));settings.setOnClickListener(v->settings());root.addView(header);View spacer=new View(this);root.addView(spacer,new LinearLayout.LayoutParams(1,ui.dp(14)));
  section(root,"Kaynak video");thumbnail=new ImageView(this);thumbnail.setScaleType(ImageView.ScaleType.FIT_CENTER);thumbnail.setBackground(ui.bg(ui.bg,ui.edge,12));panel.addView(thumbnail,new LinearLayout.LayoutParams(-1,ui.dp(160)));thumbnail.setVisibility(View.GONE);
  selection=label("Video seçilmedi");selection.setTextColor(ui.muted);button("Video seç",()->pickVideo());mediaStatus=label("Medya erişimi");mediaStatus.setTextSize(12);button("Medya erişimi",()->requestMedia(true));
  section(root,"İşlem paneli");engineStatus=label("Motor kontrol ediliyor");engineStatus.setTextColor(ui.accent);LinearLayout rings=new LinearLayout(this);panel.addView(rings);fpsRing=new DashboardStyle.Ring(ui);rateRing=new DashboardStyle.Ring(ui);progressRing=new DashboardStyle.Ring(ui);for(DashboardStyle.Ring ring:new DashboardStyle.Ring[]{fpsRing,rateRing,progressRing})rings.addView(ring,new LinearLayout.LayoutParams(0,ui.dp(112),1));progress=new ProgressBar(this,null,android.R.attr.progressBarStyleHorizontal);progress.setMax(100);progress.setProgressTintList(android.content.res.ColorStateList.valueOf(ui.accent));panel.addView(progress);status=label("Hazır bekliyor");status.setTextIsSelectable(true);
  repairButton=new Button(this);repairButton.setText(tr("Motor onarımı"));ui.button(repairButton,false);repairButton.setVisibility(View.GONE);panel.addView(repairButton);repairButton.setOnClickListener(v->openRepair(false));
  button("Motoru tekrar kontrol et",()->{if(!RenderService.busy&&!checkingEngine){prefs.edit().remove("engine_verified_v3").apply();initialize();}});
  section(root,"Çıktı ayarları");label("Çözünürlük");res=choices("720P","1080P","2K","4K","8K");res.setSelection(prefs.getInt("resolution",device.plan(0).defaultResolution));label("FPS");fps=choices("60","90","120");fps.setSelection(prefs.getInt("fps",0));
  motion=new Switch(this);motion.setText(tr("Hareket interpolasyonu"));motion.setTextColor(ui.fg);motion.setChecked(prefs.getBoolean("motion",true));panel.addView(motion);TextView hint=label("Kapalı: kare tekrarı");hint.setTextColor(ui.muted);hint.setTextSize(12);
  label("Video bitrate (15–1000 Mbps)");rate=new EditText(this);rate.setSingleLine(true);rate.setInputType(2);rate.setTextColor(ui.fg);rate.setText(prefs.getString("bitrate","15"));panel.addView(rate);SeekBar slider=new SeekBar(this);slider.setMax(985);int bps=15;try{bps=Integer.parseInt(rate.getText().toString());}catch(Exception ignored){}slider.setProgress(Math.max(0,Math.min(985,bps-15)));panel.addView(slider);slider.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener(){public void onProgressChanged(SeekBar s,int p,boolean user){if(user)rate.setText(Integer.toString(p+15));refreshRings();}public void onStartTrackingTouch(SeekBar s){}public void onStopTrackingTouch(SeekBar s){}});rate.addTextChangedListener(new android.text.TextWatcher(){public void beforeTextChanged(CharSequence s,int a,int c,int f){}public void onTextChanged(CharSequence s,int a,int b,int c){try{slider.setProgress(Math.max(0,Math.min(985,Integer.parseInt(s.toString())-15)));}catch(Exception ignored){}refreshRings();}public void afterTextChanged(android.text.Editable e){}});
  label("Codec");codec=choices("H.264","H.265");codec.setSelection(prefs.getInt("codec",0));label("Renk profili (SDR)");profile=choices(tr("Orijinal"),"OLED","AMOLED");profile.setSelection(prefs.getInt("profile",0));label("HDR");hdr=spinner("SDR","HDR10 ("+tr("Deneysel")+")","HDR10+ ("+tr("Desteklenmiyor")+")");hdr.setSelection(prefs.getInt("hdr",0));sharp=check("Keskinleştirme");sharp.setChecked(prefs.getBoolean("sharp",true));
  section(root,"Ses iyileştirme");audio=check("Ses iyileştirme");audio.setChecked(prefs.getBoolean("audio",false));label("Ses bitrate");audioRate=choices("192k","256k","320k",tr("Orijinal"));audioRate.setSelection(prefs.getInt("audioRate",2));
  section(root,"Cihaz profili");performance=spinner(tr("Otomatik"),tr("Ekonomik"),tr("Dengeli"),tr("Turbo"),tr("Kalite"));deviceInfo=label(device.summary(prefs.getInt("performance",0)));deviceInfo.setTextColor(ui.muted);performance.setSelection(prefs.getInt("performance",0));performance.setOnItemSelectedListener(new AdapterView.OnItemSelectedListener(){public void onItemSelected(AdapterView<?> parent,View view,int pos,long id){deviceInfo.setText(device.summary(pos));}public void onNothingSelected(AdapterView<?> parent){}});
  section(root,"Kayıt konumu");label("DCIM/radiscale/");panel=root;startButton=new Button(this);startButton.setText("▶  "+tr("İşlemi başlat"));ui.button(startButton,true);root.addView(startButton);startButton.setOnClickListener(v->start());button("İptal",()->RenderService.cancel());refreshRings();refreshStartButton();
 }
 void refreshRings(){if(fpsRing==null||rateRing==null||progressRing==null)return;int f=60,mb=15;try{if(fps!=null)f=Integer.parseInt(fps.getSelectedItem().toString());if(rate!=null)mb=Integer.parseInt(rate.getText().toString());}catch(Exception ignored){}fpsRing.set(""+f,"FPS",f/120f);rateRing.set(""+mb,"Mbps",mb/1000f);progressRing.set(RenderService.progress+"%","%",RenderService.progress/100f);}
 void refreshStartButton(){if(startButton!=null){boolean enable=ready&&!checkingEngine&&!RenderService.busy;startButton.setEnabled(enable);startButton.setAlpha(enable?1f:0.5f);}}
 void pickVideo(){if(RenderService.busy)return;Intent i=new Intent(Intent.ACTION_OPEN_DOCUMENT);i.setType("video/*");i.addCategory(Intent.CATEGORY_OPENABLE);i.putExtra(Intent.EXTRA_ALLOW_MULTIPLE,true);i.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION|Intent.FLAG_GRANT_PERSISTABLE_URI_PERMISSION);startActivityForResult(i,1);}
 boolean granted(String p){return checkSelfPermission(p)==android.content.pm.PackageManager.PERMISSION_GRANTED;}
 boolean mediaGranted(){if(Build.VERSION.SDK_INT>=33)return granted("android.permission.READ_MEDIA_VIDEO")||(Build.VERSION.SDK_INT>=34&&granted("android.permission.READ_MEDIA_VISUAL_USER_SELECTED"));return granted("android.permission.READ_EXTERNAL_STORAGE");}
 void refreshMediaStatus(){if(mediaStatus!=null)mediaStatus.setText(tr(mediaGranted()?"Medya izni açık":"Dosya seçici kullanılabilir"));}
 void requestMedia(boolean manual){
  if(permissionInFlight)return;if(mediaGranted()){refreshMediaStatus();if(!manual)return;}
  if(!manual&&prefs.getBoolean("media_requested",false))return;
  if(manual&&!mediaGranted()&&prefs.getBoolean("media_requested",false)&&!shouldShowRequestPermissionRationale(Build.VERSION.SDK_INT>=33?"android.permission.READ_MEDIA_VIDEO":"android.permission.READ_EXTERNAL_STORAGE")){startActivity(new Intent(android.provider.Settings.ACTION_APPLICATION_DETAILS_SETTINGS,Uri.parse("package:"+getPackageName())));return;}
  String[] permissions=Build.VERSION.SDK_INT>=34?new String[]{"android.permission.READ_MEDIA_VIDEO","android.permission.READ_MEDIA_VISUAL_USER_SELECTED"}:Build.VERSION.SDK_INT>=33?new String[]{"android.permission.READ_MEDIA_VIDEO"}:Build.VERSION.SDK_INT<29?new String[]{"android.permission.READ_EXTERNAL_STORAGE","android.permission.WRITE_EXTERNAL_STORAGE"}:new String[]{"android.permission.READ_EXTERNAL_STORAGE"};
  prefs.edit().putBoolean("media_requested",true).apply();permissionInFlight=true;requestPermissions(permissions,9);
 }
 void restoreSelection(){try{org.json.JSONArray arr=new org.json.JSONArray(prefs.getString("selected_uris","[]"));Set<String> persisted=new HashSet<>();for(UriPermission p:getContentResolver().getPersistedUriPermissions())if(p.isReadPermission())persisted.add(p.getUri().toString());for(int j=0;j<arr.length();j++)if(persisted.contains(arr.getString(j)))selected.add(arr.getString(j));}catch(Exception ignored){}}
 void persistSelection(){org.json.JSONArray arr=new org.json.JSONArray();for(String uri:selected)arr.put(uri);prefs.edit().putString("selected_uris",arr.toString()).apply();}
 int previewGeneration=0;
 void updateSelection(){
  int gen=++previewGeneration;thumbnail.setImageDrawable(null);thumbnail.setVisibility(View.GONE);
  if(selected.isEmpty()){selection.setText(tr("Video seçilmedi"));return;}
  String first=selected.get(0);int count=selected.size();selection.setText(tr("Kaynak video")+" · "+count);
  new Thread(()->{String name="";android.graphics.Bitmap bitmap=null;String info="";try(android.database.Cursor c=getContentResolver().query(Uri.parse(first),new String[]{android.provider.OpenableColumns.DISPLAY_NAME},null,null,null)){if(c!=null&&c.moveToFirst())name=c.getString(0);}catch(Exception ignored){}
   android.media.MediaMetadataRetriever m=new android.media.MediaMetadataRetriever();try{m.setDataSource(this,Uri.parse(first));String w=m.extractMetadata(android.media.MediaMetadataRetriever.METADATA_KEY_VIDEO_WIDTH),h=m.extractMetadata(android.media.MediaMetadataRetriever.METADATA_KEY_VIDEO_HEIGHT),rot=m.extractMetadata(android.media.MediaMetadataRetriever.METADATA_KEY_VIDEO_ROTATION);if("90".equals(rot)||"270".equals(rot)){String t=w;w=h;h=t;}if(w!=null&&h!=null)info=w+" × "+h;bitmap=Build.VERSION.SDK_INT>=27?m.getScaledFrameAtTime(0,android.media.MediaMetadataRetriever.OPTION_CLOSEST_SYNC,640,360):m.getFrameAtTime(0);}catch(Exception ignored){}finally{try{m.release();}catch(Exception ignored){}}
   final android.graphics.Bitmap preview=bitmap;final String title=(name==null||name.isEmpty()?tr("Kaynak video"):name)+" · "+count+(info.isEmpty()?"":"\n"+info);
   runOnUiThread(()->{if(isFinishing()||isDestroyed()||gen!=previewGeneration)return;selection.setText(title);if(preview!=null){thumbnail.setImageBitmap(preview);thumbnail.setVisibility(View.VISIBLE);}});
  }).start();
 }
 void settings(){if(RenderService.busy)return;LinearLayout l=new LinearLayout(this);l.setOrientation(1);Spinner t=new Spinner(this),d=new Spinner(this);String[] themes={"amoled","oled","light","system"},langs={"tr","en","ja","zh","ko","ru","de","ar","fr","it"};t.setAdapter(new ArrayAdapter<>(this,android.R.layout.simple_spinner_dropdown_item,new String[]{"AMOLED Black","OLED Dark",tr("Açık tema"),tr("Sistem teması")}));d.setAdapter(new ArrayAdapter<>(this,android.R.layout.simple_spinner_dropdown_item,new String[]{"Türkçe","English","日本語","简体中文","한국어","Русский","Deutsch","العربية","Français","Italiano"}));t.setSelection(Math.max(0,Arrays.asList(themes).indexOf(theme)));d.setSelection(Math.max(0,Arrays.asList(langs).indexOf(lang)));l.addView(t);l.addView(d);new AlertDialog.Builder(this).setTitle(tr("Ayarlar")).setView(l).setPositiveButton(android.R.string.ok,(x,y)->{save();prefs.edit().putString("theme",themes[t.getSelectedItemPosition()]).putString("lang",langs[d.getSelectedItemPosition()]).apply();recreate();}).setNegativeButton(android.R.string.cancel,null).show();}
 void initialize(){
  if(checkingEngine||RenderService.busy)return;
  checkingEngine=true;ready=false;engineFailed=false;repairButton.setVisibility(View.GONE);engineStatus.setText(tr("Motor kontrol ediliyor"));refreshStartButton();
  new Thread(()->{
   try{
    EngineManager.Capabilities verified=EngineManager.verify(this,prefs);
    if(!prefs.getBoolean("initialized",false)){
     prefs.edit().putBoolean("initialized",true).putInt("resolution",device.plan(0).defaultResolution).putInt("fps",0).putString("bitrate","15").apply();
    }
    runOnUiThread(()->{
     if(isFinishing()||isDestroyed())return;
     checkingEngine=false;ready=true;engineFailed=false;caps=verified;repairButton.setVisibility(View.GONE);
     engineStatus.setText(tr("Motor hazır")+" · FFmpeg "+verified.version+(verified.motion?"":"\nminterpolate · "+tr("Desteklenmiyor")));refreshStartButton();
    });
   }catch(Throwable e){
    prefs.edit().remove("engine_verified_v3").apply();
    runOnUiThread(()->{
     if(isFinishing()||isDestroyed())return;
     checkingEngine=false;ready=false;engineFailed=true;
     boolean supported=DeviceProfile.supportedAbi();
     engineStatus.setText(tr("Motor eksik")+": "+e.getClass().getSimpleName()+": "+e.getMessage());refreshStartButton();
     repairButton.setVisibility(supported?View.VISIBLE:View.GONE);
     // Try the trusted release once per app installation / OS fingerprint, not on every launch.
     if(supported&&hasWindowFocus()&&!permissionInFlight)openRepair(true);
    });
   }
  }).start();
 }
 @Override public void onWindowFocusChanged(boolean focused){
  super.onWindowFocusChanged(focused);
  if(focused){refreshMediaStatus();}if(focused&&!permissionInFlight&&engineFailed&&!checkingEngine&&!RenderService.busy&&repairButton!=null&&repairButton.getVisibility()==View.VISIBLE)openRepair(true);
 }
 void openRepair(boolean automatic){
  if(ready||checkingEngine||!engineFailed||!DeviceProfile.supportedAbi()||permissionInFlight)return;
  try{
   String stamp=EngineManager.installStamp(this);
   if(automatic&&!EngineRepairPolicy.autoRepair(ready,true,stamp,prefs.getString("engine_repair_attempted","")))return;
   // Record before launching: browser return or repeated errors cannot create an endless redirect.
   if(automatic)prefs.edit().putString("engine_repair_attempted",stamp).commit();
   String url=automatic?EngineManager.apkUrl(this):EngineRepairPolicy.RELEASES;
   Toast.makeText(this,tr("Motor indirme açıklaması"),Toast.LENGTH_LONG).show();
   startActivity(new Intent(Intent.ACTION_VIEW,Uri.parse(url)));
  }catch(Exception e){engineStatus.setText(tr("Motor eksik")+" · "+EngineRepairPolicy.RELEASES);}
 }
 @Override protected void onActivityResult(int r,int c,Intent d){super.onActivityResult(r,c,d);if(r==1&&c==RESULT_OK&&d!=null){selected.clear();if(d.getClipData()!=null){for(int j=0;j<d.getClipData().getItemCount();j++)addUri(d.getClipData().getItemAt(j).getUri());}else if(d.getData()!=null)addUri(d.getData());persistSelection();updateSelection();}}
 void addUri(Uri uri){try{getContentResolver().takePersistableUriPermission(uri,Intent.FLAG_GRANT_READ_URI_PERMISSION);}catch(SecurityException ignored){}if(!selected.contains(uri.toString()))selected.add(uri.toString());}
 void save(){prefs.edit().putInt("performance",performance.getSelectedItemPosition()).putInt("resolution",res.getSelectedItemPosition()).putInt("fps",fps.getSelectedItemPosition()).putString("bitrate",rate.getText().toString()).putInt("codec",codec.getSelectedItemPosition()).putInt("profile",profile.getSelectedItemPosition()).putInt("hdr",hdr.getSelectedItemPosition()).putBoolean("motion",motion.isChecked()).putBoolean("sharp",sharp.isChecked()).putBoolean("audio",audio.isChecked()).putInt("audioRate",audioRate.getSelectedItemPosition()).apply();}
 void start(){if(RenderService.busy)return;if(Build.VERSION.SDK_INT<29&&checkSelfPermission("android.permission.WRITE_EXTERNAL_STORAGE")!=android.content.pm.PackageManager.PERMISSION_GRANTED){requestPermissions(new String[]{"android.permission.WRITE_EXTERNAL_STORAGE"},8);return;}if(checkingEngine){status.setText(tr("Motor kontrol ediliyor"));return;}if(!ready||caps==null){status.setText(tr("Motor eksik"));return;}if(selected.isEmpty()){status.setText(tr("Video seçilmedi"));pickVideo();return;}if(motion.isChecked()&&!caps.motion){status.setText("minterpolate · "+tr("Desteklenmiyor")+" · "+tr("Kapalı: kare tekrarı"));return;}if(sharp.isChecked()&&!caps.sharp){status.setText(tr("Keskinleştirme")+" · "+tr("Desteklenmiyor"));return;}if(profile.getSelectedItemPosition()>0&&!caps.color){status.setText("eq · "+tr("Desteklenmiyor"));return;}if(audio.isChecked()&&!caps.audio){status.setText(tr("Ses iyileştirme")+" · "+tr("Desteklenmiyor"));return;}if((codec.getSelectedItemPosition()==1&&!caps.hevc)||(hdr.getSelectedItemPosition()==1&&!caps.hdr)){status.setText("HEVC / HDR10 · "+tr("Desteklenmiyor"));return;}int mb;try{mb=Integer.parseInt(rate.getText().toString());}catch(Exception e){mb=0;}if(mb<15||mb>1000){status.setText("15–1000 Mbps");return;}if(audioRate.getSelectedItemPosition()==3&&audio.isChecked()){status.setText(tr("Ses iyileştirme")+" / AAC");return;}if(hdr.getSelectedItemPosition()==2){status.setText("HDR10+ · "+tr("Desteklenmiyor"));return;}save();Intent i=new Intent(this,RenderService.class);i.putStringArrayListExtra("sources",new ArrayList<>(selected));i.putExtra("performance",performance.getSelectedItemPosition());i.putExtra("rate",mb);i.putExtra("res",res.getSelectedItemPosition());i.putExtra("fps",Integer.parseInt(fps.getSelectedItem().toString()));i.putExtra("hdr",hdr.getSelectedItemPosition());i.putExtra("color",profile.getSelectedItemPosition());i.putExtra("hevc",codec.getSelectedItemPosition()==1);i.putExtra("motion",motion.isChecked());i.putExtra("sharp",sharp.isChecked());i.putExtra("audio",audio.isChecked());i.putExtra("audioRate",new String[]{"192k","256k","320k","copy"}[audioRate.getSelectedItemPosition()]);i.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);ClipData clip=ClipData.newRawUri("video",Uri.parse(selected.get(0)));for(int n=1;n<selected.size();n++)clip.addItem(new ClipData.Item(Uri.parse(selected.get(n))));i.setClipData(clip);try{startForegroundService(i);if(Build.VERSION.SDK_INT>=33&&checkSelfPermission("android.permission.POST_NOTIFICATIONS")!=android.content.pm.PackageManager.PERMISSION_GRANTED)requestPermissions(new String[]{"android.permission.POST_NOTIFICATIONS"},7);}catch(Exception e){status.setText(e.toString());}}
 @Override public void onRequestPermissionsResult(int request,String[] permissions,int[] results){super.onRequestPermissionsResult(request,permissions,results);if(request==9){permissionInFlight=false;refreshMediaStatus();if(engineFailed&&hasWindowFocus())openRepair(true);}if(request==8&&results.length>0&&results[0]==android.content.pm.PackageManager.PERMISSION_GRANTED)start();}
 static final Map<String,String[]> translations=new HashMap<>();static {
translations.put("Kaynak video",new String[]{"Kaynak video","Source video","ソース動画","源视频","원본 영상","Исходное видео","Quellvideo","الفيديو المصدر","Vidéo source","Video sorgente"});
translations.put("Video seçilmedi",new String[]{"Video seçilmedi","No video selected","動画未選択","未选择视频","동영상 미선택","Видео не выбрано","Kein Video ausgewählt","لم يتم اختيار فيديو","Aucune vidéo sélectionnée","Nessun video selezionato"});
translations.put("Medya erişimi",new String[]{"Medya erişimi","Media access","メディアアクセス","媒体访问","미디어 접근","Доступ к медиа","Medienzugriff","الوصول إلى الوسائط","Accès aux médias","Accesso ai media"});
translations.put("Medya izni açık",new String[]{"Medya izni açık","Media permission granted","メディア許可済み","已授权媒体访问","미디어 권한 허용","Доступ разрешён","Medienzugriff erlaubt","تم منح إذن الوسائط","Accès autorisé","Accesso consentito"});
translations.put("Dosya seçici kullanılabilir",new String[]{"Dosya seçici kullanılabilir","File picker available","ファイル選択可能","可使用文件选择器","파일 선택기 사용 가능","Выбор файлов доступен","Dateiauswahl verfügbar","يمكن استخدام منتقي الملفات","Sélecteur disponible","Selettore disponibile"});
translations.put("İşlem paneli",new String[]{"İşlem paneli","Processing dashboard","処理パネル","处理面板","처리 패널","Панель обработки","Verarbeitung","لوحة المعالجة","Tableau de traitement","Pannello elaborazione"});
translations.put("Hazır bekliyor",new String[]{"Hazır bekliyor","Standing by","待機中","待机","대기 중","Ожидание","Bereit","في الانتظار","En attente","In attesa"});
translations.put("Çıktı ayarları",new String[]{"Çıktı ayarları","Output settings","出力設定","输出设置","출력 설정","Настройки вывода","Ausgabeeinstellungen","إعدادات الإخراج","Paramètres de sortie","Impostazioni output"});
translations.put("Hareket interpolasyonu",new String[]{"Hareket interpolasyonu","Motion interpolation","動き補間","运动插帧","모션 보간","Интерполяция движения","Bewegungsinterpolation","استيفاء الحركة","Interpolation de mouvement","Interpolazione movimento"});
translations.put("Kapalı: kare tekrarı",new String[]{"Kapalı: kare tekrarı","Off: frame duplication","オフ：フレーム複製","关闭：重复帧","끄기: 프레임 복제","Выкл.: повтор кадров","Aus: Bildwiederholung","إيقاف: تكرار الإطارات","Désactivé : répétition d’images","Off: duplicazione fotogrammi"});
translations.put("Kayıt konumu",new String[]{"Kayıt konumu","Save location","保存先","保存位置","저장 위치","Папка сохранения","Speicherort","موقع الحفظ","Emplacement","Posizione salvataggio"});
translations.put("Cihaz profili",new String[]{"Cihaz profili","Device profile","デバイスプロファイル","设备配置","기기 프로필","Профиль устройства","Geräteprofil","ملف الجهاز","Profil appareil","Profilo dispositivo"});
translations.put("Otomatik",new String[]{"Otomatik","Automatic","自動","自动","자동","Автоматически","Automatisch","تلقائي","Automatique","Automatico"});
translations.put("Ekonomik",new String[]{"Ekonomik","Economy","省電力","节能","절전","Экономичный","Sparmodus","اقتصادي","Économie","Risparmio"});
translations.put("Dengeli",new String[]{"Dengeli","Balanced","バランス","均衡","균형","Сбалансированный","Ausgewogen","متوازن","Équilibré","Bilanciato"});
translations.put("Turbo",new String[]{"Turbo","Turbo","ターボ","极速","터보","Турбо","Turbo","توربو","Turbo","Turbo"});
translations.put("Kalite",new String[]{"Kalite","Quality","品質","质量","품질","Качество","Qualität","الجودة","Qualité","Qualità"});
translations.put("Motor onarımı",new String[]{"Motor onarımı / İndir","Repair engine / Download","エンジン修復 / ダウンロード","修复引擎 / 下载","엔진 복구 / 다운로드","Восстановить движок / Скачать","Engine reparieren / Download","إصلاح المحرك / تنزيل","Réparer le moteur / Télécharger","Ripara motore / Scarica"});
translations.put("Motoru tekrar kontrol et",new String[]{"Motoru tekrar kontrol et","Recheck engine","エンジンを再確認","重新检查引擎","엔진 재검사","Проверить движок снова","Engine erneut prüfen","إعادة فحص المحرك","Revérifier le moteur","Ricontrolla motore"});
translations.put("Motor indirme açıklaması",new String[]{"Resmi APK açılıyor. GitHub girişi ve Android kurulum onayı gerekebilir.","Opening official APK. GitHub sign-in and Android install approval may be required.","公式 APK を開きます。ログインとインストール承認が必要な場合があります。","正在打开官方 APK，可能需要登录及安装确认。","공식 APK를 엽니다. 로그인 및 설치 승인이 필요할 수 있습니다.","Открывается официальный APK. Может потребоваться вход и подтверждение установки.","Offizielle APK wird geöffnet. Anmeldung und Installationsbestätigung können nötig sein.","يتم فتح ملف APK الرسمي. قد يلزم تسجيل الدخول وتأكيد التثبيت.","Ouverture de l’APK officiel. Connexion et autorisation d’installation possibles.","Apertura dell’APK ufficiale. Potrebbero servire accesso e conferma di installazione."});
translations.put("Video seç",new String[]{"Video seç","Select video","動画を選択","选择视频","동영상 선택","Выбрать видео","Video auswählen","اختر فيديو","Choisir une vidéo","Seleziona video"});
translations.put("Çözünürlük",new String[]{"Çözünürlük","Resolution","解像度","分辨率","해상도","Разрешение","Auflösung","الدقة","Résolution","Risoluzione"});
translations.put("Ayarlar",new String[]{"Ayarlar","Settings","設定","设置","설정","Настройки","Einstellungen","الإعدادات","Paramètres","Impostazioni"});
translations.put("İşlemi başlat",new String[]{"İşlemi başlat","Start processing","処理開始","开始处理","처리 시작","Начать обработку","Verarbeitung starten","بدء المعالجة","Démarrer","Avvia elaborazione"});
translations.put("İptal",new String[]{"İptal","Cancel","キャンセル","取消","취소","Отмена","Abbrechen","إلغاء","Annuler","Annulla"});
translations.put("Motor hazır",new String[]{"Motor hazır","Engine ready","準備完了","引擎就绪","엔진 준비","Движок готов","Engine bereit","المحرك جاهز","Moteur prêt","Motore pronto"});
translations.put("Motor eksik",new String[]{"Motor eksik","Engine missing","エンジンなし","缺少引擎","엔진 없음","Нет движка","Engine fehlt","المحرك مفقود","Moteur absent","Motore mancante"});
translations.put("Keskinleştirme",new String[]{"Keskinleştirme","Sharpen","シャープ化","锐化","선명하게","Резкость","Schärfen","زيادة الحدة","Netteté","Nitidezza"});
translations.put("Renk profili (SDR)",new String[]{"Renk profili (SDR)","Color profile (SDR)","色設定","色彩配置","색상 프로필","Цветовой профиль","Farbprofil","ملف الألوان","Profil couleur","Profilo colore"});
translations.put("Orijinal",new String[]{"Orijinal","Original","オリジナル","原始","원본","Оригинал","Original","الأصلي","Original","Originale"});
translations.put("Desteklenmiyor",new String[]{"Desteklenmiyor","Unsupported","非対応","不支持","미지원","Не поддерживается","Nicht unterstützt","غير مدعوم","Non pris en charge","Non supportato"});
translations.put("Deneysel",new String[]{"Deneysel","Experimental","実験的","实验性","실험적","Экспериментальный","Experimentell","تجريبي","Expérimental","Sperimentale"});
translations.put("Video bitrate (15–1000 Mbps)",new String[]{"Video bitrate (15–1000 Mbps)","Video bitrate (15–1000 Mbps)","映像ビットレート (15–1000 Mbps)","视频码率 (15–1000 Mbps)","영상 비트레이트 (15–1000 Mbps)","Битрейт видео (15–1000 Mbps)","Video-Bitrate (15–1000 Mbps)","معدل بت الفيديو (15–1000 Mbps)","Débit vidéo (15–1000 Mbps)","Bitrate video (15–1000 Mbps)"});
translations.put("Ses bitrate",new String[]{"Ses bitrate","Audio bitrate","音声ビットレート","音频码率","오디오 비트레이트","Битрейт аудио","Audio-Bitrate","معدل بت الصوت","Débit audio","Bitrate audio"});
translations.put("Ses iyileştirme",new String[]{"Ses iyileştirme","Audio enhancement","音声補正","音频增强","오디오 향상","Улучшение звука","Audioverbesserung","تحسين الصوت","Amélioration audio","Miglioramento audio"});
translations.put("Motor kontrol ediliyor",new String[]{"Motor kontrol ediliyor","Checking engine","エンジン確認中","检查引擎","엔진 확인 중","Проверка движка","Engine wird geprüft","جارٍ فحص المحرك","Vérification du moteur","Verifica motore"});
translations.put("Video ve motor gerekli",new String[]{"Video ve motor gerekli","Video and engine required","動画とエンジンが必要","需要视频和引擎","동영상과 엔진 필요","Требуются видео и движок","Video und Engine erforderlich","يلزم فيديو ومحرك","Vidéo et moteur requis","Video e motore necessari"});
translations.put("İşleniyor",new String[]{"İşleniyor","Processing","処理中","处理中","처리 중","Обработка","Verarbeitung","جارٍ المعالجة","Traitement","Elaborazione"});
translations.put("Kaydedildi",new String[]{"Kaydedildi","Saved","保存済み","已保存","저장됨","Сохранено","Gespeichert","تم الحفظ","Enregistré","Salvato"});
translations.put("Hata",new String[]{"Hata","Error","エラー","错误","오류","Ошибка","Fehler","خطأ","Erreur","Errore"});
translations.put("İptal edildi",new String[]{"İptal edildi","Cancelled","キャンセル済み","已取消","취소됨","Отменено","Abgebrochen","تم الإلغاء","Annulé","Annullato"});
translations.put("Açık tema",new String[]{"Açık tema","Light theme","ライトテーマ","浅色主题","밝은 테마","Светлая тема","Helles Design","سمة فاتحة","Thème clair","Tema chiaro"});
translations.put("Sistem teması",new String[]{"Sistem teması","System theme","システムテーマ","系统主题","시스템 테마","Системная тема","Systemdesign","سمة النظام","Thème système","Tema di sistema"});
}
}
