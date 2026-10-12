"use client";
/** One HTML5 player, one audio track. No voice synthesis runs during playback. */
export default function NarratedTour(){
 return <div className="w-full mx-auto max-w-[1120px]">
   <div className="video-player-frame">
     <video controls playsInline preload="metadata" poster="/images/walkthrough-poster.jpg" className="w-full aspect-video block bg-[#101733]" aria-label="TradePool Global continuous video walkthrough">
       <source src="/videos/tradepool-complete-walkthrough.mp4" type="video/mp4"/>
       <track kind="captions" src="/videos/tradepool-network-captions.vtt" srcLang="en" label="English captions" default/>
       Your browser cannot play the video. Use an up-to-date browser.
     </video>
   </div>
   <p className="text-sm text-muted mt-4 text-center leading-7">Play, pause and resume using the normal video controls. You can move the timeline to any point and turn on English captions.</p>
 </div>;
}
