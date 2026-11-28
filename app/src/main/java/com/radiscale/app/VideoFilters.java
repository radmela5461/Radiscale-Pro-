package com.radiscale.app;

/** Uses FFmpeg's display aspect ratio after autorotation (including non-square pixels). */
public final class VideoFilters {
    private static final int[] LONG = {1280,1920,2560,3840,7680};
    private static final int[] SHORT = {720,1080,1440,2160,4320};
    private VideoFilters() {}
    public static String scale(int index) {
        int l=LONG[index], s=SHORT[index];
        String w="if(gte(dar,1),min("+l+","+s+"*dar),min("+s+","+l+"*dar))";
        String h="if(gte(dar,1),min("+s+","+l+"/dar),min("+l+","+s+"/dar))";
        return "scale=w='max(2,2*floor("+w+"/2))':h='max(2,2*floor("+h+"/2))':flags=lanczos,setsar=1";
    }
    public static String sdr(int index, String fps, boolean sharp, int color, boolean motion) {
        String f=(motion?"minterpolate=fps=":"fps=")+fps+","+scale(index);
        if(sharp) f+=",unsharp=5:5:1.0:5:5:0.0";
        if(color>0) f+=",eq=contrast="+(color==1?"1.05:saturation=1.08":"1.10:saturation=1.15");
        return f;
    }
}
