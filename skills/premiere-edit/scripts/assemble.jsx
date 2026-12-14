(function(c){try{
var dst=new File(c.project);if(dst.exists)throw 'project exists';
var made=app.newProject(dst.fsName);var p=app.project;
if(new File(p.path).fsName.toLowerCase()!=dst.fsName.toLowerCase())throw 'new project not active '+made+' target '+dst.fsName+' actual '+p.path;
var root=p.rootItem,bins={},media={};
function imp(path,group){var key=group+'|'+path;if(media[key])return media[key];
var bin=bins[group]||(bins[group]=root.createBin(group)),n=bin.children.numItems;
p.importFiles([new File(path).fsName],true,bin,false);
if(bin.children.numItems!=n+1)throw 'import failed '+path;return media[key]=bin.children[n];}
var seed=imp(c.seed,'序列格式'),s=p.createNewSequenceFromClips(c.sequence,[seed],root),step=Number(s.timebase);
if(!step||Math.abs(254016000000/step-c.fps)>.001)throw 'unexpected frame rate';
s.videoTracks[0].clips[0].remove(0,0);if(s.audioTracks[0].clips.numItems)s.audioTracks[0].clips[0].remove(0,0);
function time(fr){var t=new Time();t.ticks=String(fr*step);return t;}
function put(tr,path,group,start,n,ins){
var it=imp(path,group);it.setInPoint(time(ins).ticks,4);it.setOutPoint(time(ins+n).ticks,4);
tr.overwriteClip(it,time(start).ticks);var clip=tr.clips[tr.clips.numItems-1];if(!clip||clip.projectItem.nodeId!=it.nodeId)throw 'failed to place '+path;
clip.end=time(start+n);
if(Math.abs(Number(clip.start.ticks)/step-start)>.51||Math.abs(Number(clip.end.ticks)/step-start-n)>.51)throw 'unexpected bounds '+path;return clip;}
var start=0,ov=0,vo=0;
for(var i=0;i<c.shots.length;i++){var q=c.shots[i],cl=put(s.videoTracks[0],q.source,'主画面',start,q.frames,q['in']||0);
if(q.scale!==undefined||q.position){var m=null;for(var k=0;k<cl.components.numItems;k++)if(cl.components[k].matchName=='AE.ADBE Motion')m=cl.components[k];if(!m)throw 'motion unavailable';if(q.scale!==undefined)m.properties[1].setValue(q.scale,0);if(q.position)m.properties[0].setValue(q.position,0);}
if(q.overlay){put(s.videoTracks[1],q.overlay,'包装',start,q.frames,0);ov++;}
if(q.voice){put(s.audioTracks[1],q.voice,'旁白',start+(q.voiceOffset||0),q.voiceFrames,0);vo++;}
if(q.label)s.markers.createMarker(start/c.fps).name=q.label;start+=q.frames;}
var cap=false;if(c.captions){cap=s.createCaptionTrack(imp(c.captions,'字幕'),0,0);if(!cap)throw 'caption creation failed';}
if(s.videoTracks[0].clips.numItems!=c.shots.length||s.videoTracks[1].clips.numItems!=ov||s.audioTracks[1].clips.numItems!=vo||Math.abs(Number(s.end)/step-start)>.51)throw 'sequence audit failed';
s.setPlayerPosition('0');p.save();return 'OK V1='+c.shots.length+' V2='+ov+' A2='+vo+' captions='+cap+' frames='+start+' '+p.path;
}catch(e){return 'ERROR '+e+' at '+e.line;}})(__MANIFEST__)

