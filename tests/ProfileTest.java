import com.radiscale.app.PerformanceProfile;
public class ProfileTest {
 static void eq(String got,String want){if(!got.equals(want))throw new AssertionError(got+" != "+want);}
 public static void main(String[] args){
  String[][] tests={{"Qualcomm SM8650","Qualcomm Snapdragon"},{"mt6897","MediaTek"},{"s5e9925","Samsung Exynos"},{"Google Tensor G4","Google Tensor"},{"kirin 9000","HiSilicon Kirin"},{"ums9230","UNISOC / Spreadtrum"},{"tegra","NVIDIA Tegra"},{"rk3588","Rockchip"},{"sun50i","Allwinner"},{"meson","Amlogic"},{"Intel Atom","Intel / x86"},{"AMD Ryzen","AMD"},{"bcm2711","Broadcom"},{"pxa1928","Marvell"},{"Leadcore","Leadcore"},{"omap4430","Texas Instruments"},{"Xiaomi XRING","Xiaomi XRING"},{"unknown","Generic / unknown"}};
  for(String[] row:tests)eq(PerformanceProfile.classify(row[0]),row[1]);
  for(String[] row:tests)for(int mode=0;mode<5;mode++)for(int cores:new int[]{1,4,8,16})for(long ram:new long[]{1024,4096,8192,16384}){
   PerformanceProfile p=PerformanceProfile.choose(row[1],cores,ram,ram<2048,mode);
   if(p.threads<1||p.threads>cores||p.filterThreads<1||p.filterThreads>p.threads||(ram<2048&&p.threads>2))throw new AssertionError("Invalid thread budget");
  }
  System.out.println("18 chip families + 1440 thread budget combinations passed");
 }
}
