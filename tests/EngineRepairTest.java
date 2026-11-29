import com.radiscale.app.EngineRepairPolicy;
public class EngineRepairTest {
 public static void main(String[] args){
  if(EngineRepairPolicy.autoRepair(true,true,"a",""))throw new AssertionError("Healthy engine must never download");
  if(!EngineRepairPolicy.autoRepair(false,true,"a",""))throw new AssertionError("Missing engine should offer repair");
  if(EngineRepairPolicy.autoRepair(false,true,"a","a"))throw new AssertionError("Repeated auto repair");
  if(!EngineRepairPolicy.autoRepair(false,true,"b","a"))throw new AssertionError("New installation should retry");
  if(EngineRepairPolicy.autoRepair(false,false,"a",""))throw new AssertionError("Unsupported ABI must not download same APK");
  if(!EngineRepairPolicy.apkUrl("0.6.0").endsWith("/tag/current"))throw new AssertionError("Incorrect URL");
  if(!EngineRepairPolicy.apkUrl("../other").equals(EngineRepairPolicy.RELEASES+"/tag/current"))throw new AssertionError("Invalid version URL");
  System.out.println("7 engine recovery decision tests passed");
 }
}
