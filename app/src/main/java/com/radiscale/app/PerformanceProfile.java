package com.radiscale.app;
import java.util.Locale;

/** Conservative software-rendering heuristics, not a hardware benchmark. */
public final class PerformanceProfile {
 public final String family; public final int threads,filterThreads,defaultResolution; public final String preset;
 private PerformanceProfile(String f,int t,int ft,int r,String p){family=f;threads=t;filterThreads=ft;defaultResolution=r;preset=p;}
 public static String classify(String raw){
  String s=(" "+raw+" ").toLowerCase(Locale.ROOT);
  if(s.matches(".*(google tensor|tensor|gs101|gs201|gs[3-9][0-9]{2}|zuma|zumapro|laguna|blazer).*")||s.contains(" google "))return "Google Tensor";
  if(s.matches(".*(qualcomm|snapdragon|qcom|msm[0-9]|sdm[0-9]|sm[0-9]{4}|qcs[0-9]|apq[0-9]|qcm[0-9]).*"))return "Qualcomm Snapdragon";
  if(s.matches(".*(mediatek|dimensity|helio|mt[0-9]{4}).*"))return "MediaTek";
  if(s.matches(".*(exynos|s5e[0-9]|universal[0-9]).*"))return "Samsung Exynos";
  if(s.matches(".*(kirin|hisilicon|hi[0-9]{4}).*"))return "HiSilicon Kirin";
  if(s.matches(".*(unisoc|spreadtrum|sprd|ums[0-9]|sc[0-9]{4}|t[67][0-9]{2}).*"))return "UNISOC / Spreadtrum";
  if(s.matches(".*(nvidia|tegra).*"))return "NVIDIA Tegra";
  if(s.matches(".*(rockchip|rk[0-9]{4}).*"))return "Rockchip";
  if(s.matches(".*(allwinner|sun[0-9]+i).*"))return "Allwinner";
  if(s.matches(".*(amlogic|meson|s905|s912|s922).*"))return "Amlogic";
  if(s.matches(".*(intel|atom|genuineintel|x86_64).*")&&!s.contains("amd"))return "Intel / x86";
  if(s.matches(".*(amd|ryzen|authenticamd).*"))return "AMD";
  if(s.contains("broadcom")||s.matches(".*bcm[0-9]{4}.*"))return "Broadcom";
  if(s.contains("marvell")||s.contains("pxa"))return "Marvell";
  if(s.contains("leadcore")||s.contains("lc186"))return "Leadcore";
  if(s.contains("ti omap")||s.contains("omap")||s.contains("texas instruments"))return "Texas Instruments";
  if(s.contains("xiaomi")&&(s.contains("xring")||s.contains("xr0")))return "Xiaomi XRING";
  return "Generic / unknown";
 }
 /** mode: 0 automatic, 1 economical, 2 balanced, 3 turbo, 4 quality. */
 public static PerformanceProfile choose(String family,int cores,long ramMiB,boolean lowRam,int mode){
  cores=Math.max(1,Math.min(cores,32));
  int cap=lowRam||ramMiB<3072?2:ramMiB<6144?4:ramMiB<10240?6:8;
  int t=Math.max(1,Math.min(cap,Math.max(1,cores-1)));
  String preset="veryfast";
  int filters=Math.min(3,t);
  switch(family){
   case "Qualcomm Snapdragon": t=Math.min(t,6); filters=Math.min(t,3); break;
   case "MediaTek": t=Math.min(t,5); filters=Math.min(t,2); break;
   case "Samsung Exynos": t=Math.min(t,4); filters=Math.min(t,2); break;
   case "Google Tensor": t=Math.min(t,4); filters=Math.min(t,2); break;
   case "HiSilicon Kirin": t=Math.min(t,4); filters=Math.min(t,2); break;
   case "UNISOC / Spreadtrum": t=Math.min(t,3); filters=Math.min(t,2); preset="superfast"; break;
   case "Xiaomi XRING": t=Math.min(t,6); filters=Math.min(t,3); break;
   case "NVIDIA Tegra": case "Intel / x86": case "AMD": t=Math.min(t,6); filters=Math.min(t,3); break;
   default: t=Math.min(t,3); filters=Math.min(t,2); break;
  }
  if(mode==1){t=Math.min(t,2);filters=1;preset="ultrafast";}
  if(mode==2){t=Math.min(t,4);filters=Math.min(t,2);preset="veryfast";}
  if(mode==3){t=Math.max(1,Math.min(cap,cores));filters=Math.min(t,4);preset="superfast";}
  if(mode==4){preset="fast";}
  if(lowRam||ramMiB<3072){t=Math.min(t,2);filters=1;if(mode!=4)preset="superfast";}
  return new PerformanceProfile(family,t,Math.max(1,filters),lowRam||ramMiB<4096?0:1,preset);
 }
}
