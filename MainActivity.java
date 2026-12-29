package app.simplefasting;
import android.app.Activity;
import android.app.AlertDialog;
import android.app.DatePickerDialog;
import java.util.Calendar;
import android.text.format.DateFormat;
import android.os.Bundle;
import android.content.*;
import android.webkit.*;
import android.widget.*;
import android.view.*;
import android.net.Uri;
import java.io.*;
import java.nio.charset.StandardCharsets;

public final class MainActivity extends Activity {
    private WebView web;
    private SharedPreferences prefs;
    public final class Timer {
        @JavascriptInterface public void chooseStart(){runOnUiThread(()->showOptions());}
        @JavascriptInterface public void edit(){runOnUiThread(()->pickMeal());}
        @JavascriptInterface public void finishFast(){runOnUiThread(()->{
            long start=Long.parseLong(prefs.getString("start","0"));
            long now=System.currentTimeMillis();
            if(start>now){
                new AlertDialog.Builder(MainActivity.this).setTitle("Cancel scheduled start?")
                  .setMessage(localLabel(start))
                  .setNegativeButton("Keep",null).setPositiveButton("Cancel start",(d,w)->
                      web.evaluateJavascript("cancelScheduled("+start+")",null)).show();
                return;
            }
            long elapsed=(now-start)/60000;
            new AlertDialog.Builder(MainActivity.this).setTitle("End fast?")
              .setMessage("You’ve fasted for "+elapsed/60+"h "+elapsed%60+"m. Ending clears the timer.")
              .setNegativeButton("Cancel",null).setPositiveButton("End fast",(d,w)->
                  web.evaluateJavascript("if(start==="+start+" && start<=Date.now())begin(0);else tick()",null)).show();
        });}
        @JavascriptInterface public String localLabel(long time){
            Calendar now=Calendar.getInstance(), then=Calendar.getInstance();
            then.setTimeInMillis(time);
            String day=DateFormat.format(now.get(Calendar.YEAR)==then.get(Calendar.YEAR)?"MMM d":"MMM d, yyyy",then).toString();
            int step=time>now.getTimeInMillis()?1:-1;
            for(int n=0;n<2;n++){
                if(now.get(Calendar.YEAR)==then.get(Calendar.YEAR)&&now.get(Calendar.DAY_OF_YEAR)==then.get(Calendar.DAY_OF_YEAR)){
                    day=n==0?"Today":step==1?"Tomorrow":"Yesterday";break;
                }
                now.add(Calendar.DATE,step);
            }
            return day+" · "+DateFormat.getTimeFormat(MainActivity.this).format(then.getTime());
        }
        @JavascriptInterface public String load(){return prefs.getString("start","0");}
        @JavascriptInterface public void save(String t){
            if(t.matches("[0-9]{1,15}"))prefs.edit().putString("start",t).apply();
        }
    }
    private int dp(int v){return Math.round(v*getResources().getDisplayMetrics().density);}
    private Button option(String title,boolean main){
        Button b=new Button(this);
        b.setText(title);b.setAllCaps(false);b.setTextSize(main?21:17);
        b.setStateListAnimator(null);b.setTextColor(main?0xff0b0d0e:0xfff3f3ef);
        android.graphics.drawable.GradientDrawable bg=new android.graphics.drawable.GradientDrawable();
        bg.setColor(main?0xff5bd66f:0xff1e2124);bg.setCornerRadius(dp(16));
        b.setBackground(new android.graphics.drawable.RippleDrawable(android.content.res.ColorStateList.valueOf(main?0x330b0d0e:0x33ffffff),bg,null));
        return b;
    }
    private void showOptions(){
        LinearLayout box=new LinearLayout(this);box.setOrientation(LinearLayout.VERTICAL);
        box.setPadding(dp(20),dp(18),dp(20),0);
        Button now=option("Start now",true),edit=option("Set start time",false);
        box.addView(now,-1,dp(68));LinearLayout.LayoutParams row=new LinearLayout.LayoutParams(-1,dp(56));row.topMargin=dp(8);
        box.addView(edit,row);
        ScrollView scroll=new ScrollView(this);scroll.addView(box);
        AlertDialog dialog=new AlertDialog.Builder(this).setTitle("Start fast").setView(scroll).setNegativeButton("Cancel",null).show();
        now.setOnClickListener(v->{dialog.dismiss();web.evaluateJavascript("begin(Date.now())",null);});
        edit.setOnClickListener(v->{dialog.dismiss();pickMeal();});
    }
    private void pickMeal(){
        long saved=Long.parseLong(prefs.getString("start","0"));
        Calendar day=Calendar.getInstance();
        if(saved>0)day.setTimeInMillis(saved);
        LinearLayout box=new LinearLayout(this);
        box.setOrientation(LinearLayout.VERTICAL);
        box.setGravity(Gravity.CENTER);
        box.setFocusableInTouchMode(true);
        Button date=new Button(this,null,android.R.attr.borderlessButtonStyle);
        date.setAllCaps(false);
        date.setTextColor(0xff5bd66f);
        date.setTextSize(18);
        Runnable refresh=()->date.setText(DateFormat.getMediumDateFormat(this).format(day.getTime())+"  ▾");
        refresh.run();
        date.setOnClickListener(v->{
            DatePickerDialog calendar=new DatePickerDialog(this,(picker,y,m,d)->{
                // Keep the date independent of any skipped hour on a daylight saving change.
                day.set(y,m,d,12,0);refresh.run();
            },day.get(Calendar.YEAR),day.get(Calendar.MONTH),day.get(Calendar.DAY_OF_MONTH));
            calendar.show();
        });
        box.addView(date);
        TimePicker clock=(TimePicker)getLayoutInflater().inflate(R.layout.time,box,false);
        clock.setIs24HourView(DateFormat.is24HourFormat(this));
        clock.setHour(day.get(Calendar.HOUR_OF_DAY));clock.setMinute(day.get(Calendar.MINUTE));
        box.addView(clock);
        ScrollView scroll=new ScrollView(this);scroll.addView(box);
        AlertDialog dialog=new AlertDialog.Builder(this).setTitle("Set start time").setView(scroll)
          .setNegativeButton("Cancel",null).setPositiveButton(saved>0?"Save":"Start",null).show();
        box.requestFocus();
        dialog.getButton(AlertDialog.BUTTON_POSITIVE).setOnClickListener(v->{
            box.requestFocus();clock.clearFocus();
            Calendar orig=Calendar.getInstance();orig.setTimeInMillis(saved);
            if(saved>0
                    && day.get(Calendar.YEAR)==orig.get(Calendar.YEAR)
                    && day.get(Calendar.DAY_OF_YEAR)==orig.get(Calendar.DAY_OF_YEAR)
                    && clock.getHour()==orig.get(Calendar.HOUR_OF_DAY)
                    && clock.getMinute()==orig.get(Calendar.MINUTE)){dialog.dismiss();return;}
            Calendar candidate=(Calendar)day.clone();
            candidate.set(Calendar.HOUR_OF_DAY,clock.getHour());candidate.set(Calendar.MINUTE,clock.getMinute());
            candidate.set(Calendar.SECOND,0);candidate.set(Calendar.MILLISECOND,0);
            long t=candidate.getTimeInMillis();
            if(t<=0||candidate.get(Calendar.HOUR_OF_DAY)!=clock.getHour()||candidate.get(Calendar.MINUTE)!=clock.getMinute()){
                Toast.makeText(this,"Choose a valid local time",Toast.LENGTH_SHORT).show();return;
            }
            web.evaluateJavascript("begin("+t+")",null);dialog.dismiss();
        });
    }
    @Override public void onCreate(Bundle state){
        super.onCreate(state);
        prefs=getSharedPreferences("timer",MODE_PRIVATE);
        FrameLayout frame=new FrameLayout(this);
        frame.setBackgroundColor(0xff111315);
        frame.setOnApplyWindowInsetsListener((v,i)->{
            if(android.os.Build.VERSION.SDK_INT>=30){
                android.graphics.Insets s=i.getInsets(WindowInsets.Type.systemBars()|WindowInsets.Type.displayCutout());
                v.setPadding(s.left,s.top,s.right,s.bottom);
            } else v.setPadding(i.getSystemWindowInsetLeft(),i.getSystemWindowInsetTop(),i.getSystemWindowInsetRight(),i.getSystemWindowInsetBottom());
            return i.consumeSystemWindowInsets();
        });
        web=new WebView(this);
        frame.addView(web);setContentView(frame);
        web.setBackgroundColor(0xff111315);
        WebSettings s=web.getSettings();
        s.setAllowFileAccess(false);s.setAllowContentAccess(false);s.setBlockNetworkLoads(true);
        s.setJavaScriptEnabled(true);web.addJavascriptInterface(new Timer(),"Fasting");
        web.setWebChromeClient(new WebChromeClient());
        web.setWebViewClient(new WebViewClient(){
            @Override public boolean shouldOverrideUrlLoading(WebView v,WebResourceRequest r){
                return true;
            }
        });
        try(InputStream in=getAssets().open("index.html");ByteArrayOutputStream buf=new ByteArrayOutputStream()){
            byte[] bytes=new byte[8192];int n;
            while((n=in.read(bytes))!=-1)buf.write(bytes,0,n);
            web.loadDataWithBaseURL("https://appassets.androidplatform.net/",buf.toString("UTF-8"),"text/html","UTF-8",null);
        }catch(IOException e){throw new IllegalStateException(e);}
    }
    @Override public void onBackPressed(){web.evaluateJavascript("back()",value->{if(!"true".equals(value))moveTaskToBack(true);});}
    @Override public void onResume(){super.onResume();web.onResume();web.evaluateJavascript("if(window.tick)tick()",null);}
    @Override public void onPause(){web.onPause();super.onPause();}
}
