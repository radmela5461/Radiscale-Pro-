package com.radiscale.app;

/** Pure decision rules; never load executable code from external storage or root paths. */
public final class EngineRepairPolicy {
 private EngineRepairPolicy(){}
 public static final String RELEASES="https://github.com/radmela5461/Radiscale-Pro-/releases";
 public static String apkUrl(String version){return RELEASES+"/tag/current";}
 public static boolean autoRepair(boolean ready,boolean supported,String stamp,String attempted){
  return !ready&&supported&&stamp!=null&&!stamp.isEmpty()&&!stamp.equals(attempted);
 }
}
