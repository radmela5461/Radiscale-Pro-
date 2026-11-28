package com.radiscale.app;
import android.app.*;import android.os.*;import android.content.*;import android.net.Uri;import android.widget.*;import android.view.*;import java.util.*;import com.arthenica.ffmpegkit.*;
public class MainActivity extends Activity {
 LinearLayout panel;TextView status,selection;ProgressBar progress;Spinner res,fps,codec,profile,hdr,audioRate,performance;DeviceProfile device;TextView deviceInfo;SharedPreferences prefs;String lang,theme;volatile boolean ready=false;boolean checkingEngine=false,engineFailed=false;Button repairButton;EditText rate;CheckBox sharp,audio;ArrayList<String> selected=new ArrayList<>();Handler handler=new Handler(Looper.getMainLooper());
 TextView label(String s){TextView t=new TextView(this);t.setText(tr(s));t.setTextSize(16);panel.addView(t);return t;}
 Spinner spinner(String... values){Spinner s=new Spinner(this);s.setAdapter(new ArrayAdapter<String>(this,android.R.layout.simple_spinner_dropdown_item,values));panel.addView(s);return s;}
 void button(String s,Runnable r){Button b=new Button(this);b.setText(tr(s));panel.addView(b);b.setOnClickListener(v->r.run());}
 CheckBox check(String s){CheckBox b=new CheckBox(this);b.setText(tr(s));panel.addView(b);return b;}
 String tr(String key){return translate(key,lang);}
 static String translate(String key,String lang){String[] langs={"tr","en","ja","zh","ko","ru","de","ar","fr","it"};int i=Arrays.asList(langs).indexOf(lang);if(i<0)i=0;String[] a=translations.get(key);return a==null?key:a[i];}
 @Override public void onCreate(Bundle b){prefs=getSharedPreferences("settings",0);lang=prefs.getString("lang","tr");theme=prefs.getString("theme","amoled");boolean light=theme.equals("light")||(theme.equals("system")&&(getResources().getConfiguration().uiMode&48)==16);setTheme(light?android.R.style.Theme_Material_Light_NoActionBar:android.R.style.Theme_Material_NoActionBar);super.onCreate(b);if(b!=null&&b.getStringArrayList("selected")!=null)selected=b.getStringArrayList("selected");device=new DeviceProfile(this);show();initialize();}
 @Override protected void onSaveInstanceState(Bundle b){b.putStringArrayList("selected",selected);super.onSaveInstanceState(b);}
 @Override protected void onStart(){super.onStart();handler.post(tick);}
 @Override protected void onStop(){handler.removeCallbacks(tick);super.onStop();}
 String lastState="";
 final Runnable tick=new Runnable(){public void run(){if(RenderService.busy||!RenderService.state.equals(lastState)){lastState=RenderService.state;if(!lastState.isEmpty())status.setText(tr(RenderService.state)+" "+RenderService.detail);progress.setProgress(RenderService.progress);}handler.postDelayed(this,500);}};
 void show(){ScrollView scroll=new ScrollView(this);panel=new LinearLayout(this);panel.setOrientation(1);panel.setLayoutDirection(lang.equals("ar")?View.LAYOUT_DIRECTION_RTL:View.LAYOUT_DIRECTION_LTR);if(theme.equals("amoled")){panel.setBackgroundColor(0xff000000);scroll.setBackgroundColor(0xff000000);}else if(theme.equals("oled")){panel.setBackgroundColor(0xff171824);scroll.setBackgroundColor(0xff171824);}panel.setPadding(32,32,32,32);scroll.addView(panel);setContentView(scroll);label("RADISCALE PRO · 0.6.0").setTextSize(25);label("Cihaz profili");performance=spinner(tr("Otomatik"),tr("Ekonomik"),tr("Dengeli"),tr("Turbo"),tr("Kalite"));deviceInfo=label(device.summary(prefs.getInt("performance",0)));performance.setSelection(prefs.getInt("performance",0));performance.setOnItemSelectedListener(new android.widget.AdapterView.OnItemSelectedListener(){public void onItemSelected(android.widget.AdapterView<?> parent,View view,int pos,long id){deviceInfo.setText(device.summary(pos));}public void onNothingSelected(android.widget.AdapterView<?> parent){}});button("Video seç",()->{if(RenderService.busy)return;Intent i=new Intent(Intent.ACTION_OPEN_DOCUMENT);i.setType("video/*");i.addCategory(Intent.CATEGORY_OPENABLE);i.putExtra(Intent.EXTRA_ALLOW_MULTIPLE,true);i.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION|Intent.FLAG_GRANT_PERSISTABLE_URI_PERMISSION);startActivityForResult(i,1);});selection=label("Video seç");selection.setText(tr("Video seç")+" · "+selected.size());label("Çözünürlük");res=spinner("720P","1080P","2K","4K","8K");res.setSelection(prefs.getInt("resolution",device.plan(0).defaultResolution));label("FPS");fps=spinner("60","90","120");fps.setSelection(prefs.getInt("fps",0));label("Video bitrate (15–1000 Mbps)");rate=new EditText(this);rate.setInputType(2);rate.setText(prefs.getString("bitrate","15"));panel.addView(rate);label("Codec");codec=spinner("H.264","H.265");codec.setSelection(prefs.getInt("codec",0));label("Renk profili (SDR)");profile=spinner(tr("Orijinal"),"OLED","AMOLED");profile.setSelection(prefs.getInt("profile",0));label("HDR");hdr=spinner("SDR","HDR10 ("+tr("Deneysel")+")","HDR10+ ("+tr("Desteklenmiyor")+")");hdr.setSelection(prefs.getInt("hdr",0));sharp=check("Keskinleştirme");sharp.setChecked(prefs.getBoolean("sharp",true));audio=check("Ses iyileştirme");audio.setChecked(prefs.getBoolean("audio",false));label("Ses bitrate");audioRate=spinner("192k","256k","320k",tr("Orijinal"));audioRate.setSelection(prefs.getInt("audioRate",2));label("DCIM/radiscale/");button("İşlemi başlat",()->start());button("İptal",()->RenderService.cancel());progress=new ProgressBar(this,null,android.R.attr.progressBarStyleHorizontal);progress.setMax(100);panel.addView(progress);status=label("Motor kontrol ediliyor");repairButton=new Button(this);repairButton.setText(tr("Motor onarımı"));repairButton.setVisibility(View.GONE);panel.addView(repairButton);repairButton.setOnClickListener(v->openRepair(false));button("Motoru tekrar kontrol et",()->{if(!RenderService.busy&&!checkingEngine){prefs.edit().remove("engine_verified_v2").apply();initialize();}});button("Ayarlar",()->settings());}
 void settings(){if(RenderService.busy)return;LinearLayout l=new LinearLayout(this);l.setOrientation(1);Spinner t=new Spinner(this),d=new Spinner(this);String[] themes={"amoled","oled","light","system"},langs={"tr","en","ja","zh","ko","ru","de","ar","fr","it"};t.setAdapter(new ArrayAdapter<>(this,android.R.layout.simple_spinner_dropdown_item,new String[]{"AMOLED Black","OLED Dark",tr("Açık tema"),tr("Sistem teması")}));d.setAdapter(new ArrayAdapter<>(this,android.R.layout.simple_spinner_dropdown_item,new String[]{"Türkçe","English","日本語","简体中文","한국어","Русский","Deutsch","العربية","Français","Italiano"}));t.setSelection(Math.max(0,Arrays.asList(themes).indexOf(theme)));d.setSelection(Math.max(0,Arrays.asList(langs).indexOf(lang)));l.addView(t);l.addView(d);new AlertDialog.Builder(this).setTitle(tr("Ayarlar")).setView(l).setPositiveButton(android.R.string.ok,(x,y)->{save();prefs.edit().putString("theme",themes[t.getSelectedItemPosition()]).putString("lang",langs[d.getSelectedItemPosition()]).apply();recreate();}).setNegativeButton(android.R.string.cancel,null).show();}
 void initialize(){
  if(checkingEngine||RenderService.busy)return;
  checkingEngine=true;ready=false;engineFailed=false;repairButton.setVisibility(View.GONE);status.setText(tr("Motor kontrol ediliyor"));
  new Thread(()->{
   try{
    String version=EngineManager.verify(this,prefs);
    if(!prefs.getBoolean("initialized",false)){
     prefs.edit().putBoolean("initialized",true).putInt("resolution",device.plan(0).defaultResolution).putInt("fps",0).putString("bitrate","15").apply();
    }
    runOnUiThread(()->{
     if(isFinishing()||isDestroyed())return;
     checkingEngine=false;ready=true;engineFailed=false;repairButton.setVisibility(View.GONE);
     status.setText(tr("Motor hazır")+" · FFmpeg "+version);
    });
   }catch(Throwable e){
    prefs.edit().remove("engine_verified_v2").apply();
    runOnUiThread(()->{
     if(isFinishing()||isDestroyed())return;
     checkingEngine=false;ready=false;engineFailed=true;
     boolean supported=DeviceProfile.supportedAbi();
     status.setText(tr("Motor eksik")+": "+e.getClass().getSimpleName()+": "+e.getMessage());
     repairButton.setVisibility(supported?View.VISIBLE:View.GONE);
     // Try the trusted release once per app installation / OS fingerprint, not on every launch.
     if(supported&&hasWindowFocus())openRepair(true);
    });
   }
  }).start();
 }
 @Override public void onWindowFocusChanged(boolean focused){
  super.onWindowFocusChanged(focused);
  if(focused&&engineFailed&&!checkingEngine&&!RenderService.busy&&repairButton!=null&&repairButton.getVisibility()==View.VISIBLE)openRepair(true);
 }
 void openRepair(boolean automatic){
  if(ready||checkingEngine||!engineFailed||!DeviceProfile.supportedAbi())return;
  try{
   String stamp=EngineManager.installStamp(this);
   if(automatic&&!EngineRepairPolicy.autoRepair(ready,true,stamp,prefs.getString("engine_repair_attempted","")))return;
   // Record before launching: browser return or repeated errors cannot create an endless redirect.
   if(automatic)prefs.edit().putString("engine_repair_attempted",stamp).commit();
   String url=automatic?EngineManager.apkUrl(this):EngineRepairPolicy.RELEASES;
   Toast.makeText(this,tr("Motor indirme açıklaması"),Toast.LENGTH_LONG).show();
   startActivity(new Intent(Intent.ACTION_VIEW,Uri.parse(url)));
  }catch(Exception e){status.setText(tr("Motor eksik")+" · "+EngineRepairPolicy.RELEASES);}
 }
 @Override protected void onActivityResult(int r,int c,Intent d){super.onActivityResult(r,c,d);if(r==1&&c==RESULT_OK&&d!=null){selected.clear();if(d.getClipData()!=null){for(int j=0;j<d.getClipData().getItemCount();j++)addUri(d.getClipData().getItemAt(j).getUri());}else if(d.getData()!=null)addUri(d.getData());selection.setText(tr("Video seç")+" · "+selected.size());}}
 void addUri(Uri uri){try{getContentResolver().takePersistableUriPermission(uri,Intent.FLAG_GRANT_READ_URI_PERMISSION);}catch(SecurityException ignored){}if(!selected.contains(uri.toString()))selected.add(uri.toString());}
 void save(){prefs.edit().putInt("performance",performance.getSelectedItemPosition()).putInt("resolution",res.getSelectedItemPosition()).putInt("fps",fps.getSelectedItemPosition()).putString("bitrate",rate.getText().toString()).putInt("codec",codec.getSelectedItemPosition()).putInt("profile",profile.getSelectedItemPosition()).putInt("hdr",hdr.getSelectedItemPosition()).putBoolean("sharp",sharp.isChecked()).putBoolean("audio",audio.isChecked()).putInt("audioRate",audioRate.getSelectedItemPosition()).apply();}
 void start(){if(RenderService.busy)return;if(Build.VERSION.SDK_INT<29&&checkSelfPermission("android.permission.WRITE_EXTERNAL_STORAGE")!=android.content.pm.PackageManager.PERMISSION_GRANTED){requestPermissions(new String[]{"android.permission.WRITE_EXTERNAL_STORAGE"},8);return;}if(!ready||selected.isEmpty()){status.setText(tr("Video ve motor gerekli"));return;}int mb;try{mb=Integer.parseInt(rate.getText().toString());}catch(Exception e){mb=0;}if(mb<15||mb>1000){status.setText("15–1000 Mbps");return;}if(audioRate.getSelectedItemPosition()==3&&audio.isChecked()){status.setText(tr("Ses iyileştirme")+" / AAC");return;}if(hdr.getSelectedItemPosition()==2){status.setText("HDR10+ · "+tr("Desteklenmiyor"));return;}save();Intent i=new Intent(this,RenderService.class);i.putStringArrayListExtra("sources",new ArrayList<>(selected));i.putExtra("performance",performance.getSelectedItemPosition());i.putExtra("rate",mb);i.putExtra("res",res.getSelectedItemPosition());i.putExtra("fps",Integer.parseInt(fps.getSelectedItem().toString()));i.putExtra("hdr",hdr.getSelectedItemPosition());i.putExtra("color",profile.getSelectedItemPosition());i.putExtra("hevc",codec.getSelectedItemPosition()==1);i.putExtra("sharp",sharp.isChecked());i.putExtra("audio",audio.isChecked());i.putExtra("audioRate",new String[]{"192k","256k","320k","copy"}[audioRate.getSelectedItemPosition()]);try{startForegroundService(i);if(Build.VERSION.SDK_INT>=33&&checkSelfPermission("android.permission.POST_NOTIFICATIONS")!=android.content.pm.PackageManager.PERMISSION_GRANTED)requestPermissions(new String[]{"android.permission.POST_NOTIFICATIONS"},7);}catch(Exception e){status.setText(e.toString());}}
 @Override public void onRequestPermissionsResult(int request,String[] permissions,int[] results){super.onRequestPermissionsResult(request,permissions,results);if(request==8&&results.length>0&&results[0]==android.content.pm.PackageManager.PERMISSION_GRANTED)start();}
 static final Map<String,String[]> translations=new HashMap<>();static {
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
