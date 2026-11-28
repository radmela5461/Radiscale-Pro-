package com.radiscale.app;
import android.widget.Button;
import android.widget.LinearLayout;
import android.view.ViewGroup;

/** Visible buttons and a single synchronous selection state, independent of layout callbacks. */
public final class ChoiceBar extends LinearLayout {
 public interface Listener { void changed(int index); }
 private final DashboardStyle style;
 private final String[] labels;
 private final Button[] buttons;
 private int selected=-1;
 private Listener listener;
 public ChoiceBar(DashboardStyle style,String... labels){
  super(style.c);
  if(labels.length==0)throw new IllegalArgumentException("Empty choice group");
  this.style=style;this.labels=labels.clone();buttons=new Button[labels.length];setOrientation(HORIZONTAL);
  for(int i=0;i<labels.length;i++){
   final int index=i;Button button=new Button(getContext());button.setText(labels[i]);button.setId(generateViewId());
   LayoutParams p=new LayoutParams(0,ViewGroup.LayoutParams.WRAP_CONTENT,1);p.setMargins(style.dp(2),style.dp(3),style.dp(2),style.dp(3));
   addView(button,p);buttons[i]=button;
   button.setOnClickListener(v->{setSelection(index);if(listener!=null)listener.changed(selected);});
  }
  setSelection(0);
 }
 public void setOnChoiceChanged(Listener l){listener=l;}
 public void setSelection(int index){
  selected=Math.max(0,Math.min(labels.length-1,index));
  for(int i=0;i<buttons.length;i++){Button b=buttons[i];b.setSelected(i==selected);style.chip(b,i==selected);}
 }
 public int getSelectedItemPosition(){return selected;}
 public String getSelectedItem(){return labels[selected];}
}
