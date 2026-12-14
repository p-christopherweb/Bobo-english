/* Bobo English — pont Android (Capacitor).
   Dans l'app Android, la WebView n'a ni reconnaissance vocale (SpeechRecognition) ni synthèse vocale fiable (speechSynthesis).
   Ce fichier les remplace par les services Android natifs, sans toucher au code du jeu.
   Il gère aussi le bouton Retour d'Android et la mise en arrière-plan. Il ne fait rien dans un navigateur ordinaire. */
(function(){
  var C=window.Capacitor;
  if(!C||!C.isNativePlatform||!C.isNativePlatform())return;
  var P=C.Plugins||{};
  document.documentElement.classList.add('native');

  /* ---------- synthèse vocale : TextToSpeech natif ---------- */
  var TTS=P.TextToSpeech;
  if(TTS){
    var VO=[],q=[],busy=false,curU=null;
    try{TTS.getSupportedVoices().then(function(r){VO=((r&&r.voices)||[]).map(function(v,i){return{name:v.name||('voice'+i),lang:(v.lang||'').replace('_','-'),voiceURI:v.voiceURI||String(i),localService:true,default:!!v.default,_i:i}});var ss=window.speechSynthesis;if(ss&&typeof ss.onvoiceschanged==='function')ss.onvoiceschanged()}).catch(function(){})}catch(e){}
    function U(t){this.text=t||'';this.lang='en-US';this.rate=1;this.pitch=1;this.volume=1;this.voice=null}
    function fire(u,ev,extra){var f=u&&u['on'+ev];if(typeof f==='function'){try{f(Object.assign({type:ev,utterance:u},extra||{}))}catch(e){}}}
    function next(){
      if(busy||!q.length)return;var u=q.shift();busy=true;curU=u;ss.speaking=true;
      var o={text:u.text,lang:u.lang||'en-US',rate:Math.max(.1,Math.min(2,u.rate||1)),pitch:u.pitch||1,volume:u.volume==null?1:u.volume,category:'playback'};
      if(u.voice&&u.voice._i!=null)o.voice=u.voice._i;
      fire(u,'start');
      TTS.speak(o).then(function(){if(curU!==u)return;busy=false;curU=null;ss.speaking=false;fire(u,'end');next()})
        .catch(function(e){if(curU!==u)return;busy=false;curU=null;ss.speaking=false;fire(u,'error',{error:'synthesis-failed'});next()});
    }
    var ss={speaking:false,pending:false,paused:false,onvoiceschanged:null,
      getVoices:function(){return VO},
      speak:function(u){q.push(u);next()},
      cancel:function(){var u=curU;q=[];busy=false;curU=null;ss.speaking=false;try{TTS.stop()}catch(e){}if(u)fire(u,'error',{error:'interrupted'})},
      pause:function(){},resume:function(){},
      addEventListener:function(n,f){if(n==='voiceschanged')ss.onvoiceschanged=f},removeEventListener:function(){}};
    try{Object.defineProperty(window,'speechSynthesis',{value:ss,configurable:true})}catch(e){window.speechSynthesis=ss}
    window.SpeechSynthesisUtterance=U;
  }

  /* ---------- reconnaissance vocale : SpeechRecognizer d'Android ---------- */
  var SRP=P.SpeechRecognition;
  if(SRP){
    function R(){this.lang='en-US';this.interimResults=false;this.maxAlternatives=5;this.continuous=false;this._live=false}
    R.prototype._err=function(code){if(typeof this.onerror==='function')this.onerror({error:code})};
    R.prototype._end=function(){if(!this._live)return;this._live=false;if(typeof this.onend==='function')this.onend({})};
    R.prototype.start=function(){
      var self=this;self._live=true;
      (async function(){
        try{
          var p=await SRP.checkPermissions();
          if(!p||p.speechRecognition!=='granted')p=await SRP.requestPermissions();
          if(!p||p.speechRecognition!=='granted'){self._err('not-allowed');return self._end()}
          var av=await SRP.available();
          if(!av||!av.available){self._err('service-not-allowed');return self._end()}
          if(typeof self.onstart==='function')self.onstart({});
          if(typeof self.onaudiostart==='function')self.onaudiostart({});
          var r=await SRP.start({language:self.lang||'en-US',maxResults:Math.max(1,self.maxAlternatives||5),partialResults:false,popup:false});
          if(!self._live)return;
          var m=(r&&r.matches)||[];
          if(m.length){
            var res=m.map(function(t,i){return{transcript:String(t),confidence:i?0.5:0.9}});res.isFinal=true;
            if(typeof self.onresult==='function')self.onresult({resultIndex:0,results:[res]});
          }else self._err('no-speech');
        }catch(e){var msg=String(e&&(e.message||e)||'');self._err(/permission/i.test(msg)?'not-allowed':'no-speech')}
        self._end();
      })();
    };
    R.prototype.stop=function(){try{SRP.stop()}catch(e){}};
    R.prototype.abort=function(){try{SRP.stop()}catch(e){}this._end()};
    window.SpeechRecognition=R;window.webkitSpeechRecognition=R;
  }


  /* ---------- sauvegarde doublée dans le stockage natif d'Android ----------
     La vue web écrit localStorage sur le disque avec un léger délai. Si Android ferme l'app juste après une partie,
     la dernière progression pourrait se perdre. Chaque sauvegarde du jeu est donc aussi copiée dans les préférences
     natives (Capacitor Preferences) ; au démarrage, la copie la plus récente est remise en place. */
  var PREF=P.Preferences,KEY='bobo-english-v2',TK='bobo-native-t';
  if(PREF){
    try{
      var LS=window.localStorage,oSet=Storage.prototype.setItem,oRem=Storage.prototype.removeItem;
      Storage.prototype.setItem=function(k,v){oSet.call(this,k,v);
        if(this===LS&&k===KEY){var t=Date.now();try{oSet.call(LS,TK,String(t))}catch(e){}
          try{PREF.set({key:'bobo-save',value:JSON.stringify({t:t,v:String(v)})}).catch(function(){})}catch(e){}}};
      Storage.prototype.removeItem=function(k){oRem.call(this,k);if(this===LS&&k===KEY){try{PREF.remove({key:'bobo-save'})}catch(e){}}};
      PREF.get({key:'bobo-save'}).then(function(r){
        if(!r||!r.value)return;var o=JSON.parse(r.value),lt=+(LS.getItem(TK)||0);
        if(o&&o.t>lt&&typeof o.v==='string'&&o.v!==LS.getItem(KEY)){
          oSet.call(LS,KEY,o.v);oSet.call(LS,TK,String(o.t));
          if(!sessionStorage.getItem('bobo-restored')){sessionStorage.setItem('bobo-restored','1');location.reload()}
        }
      }).catch(function(){});
    }catch(e){}
  }

  /* ---------- bouton Retour d'Android et mise en arrière-plan ---------- */
  var App=P.App;
  function vis(el){return el&&el.offsetParent!==null&&!el.hidden}
  if(App){
    App.addListener('backButton',function(){
      var v=(window.BOBO_APP&&BOBO_APP.view)||'';
      if(v==='pause')return; /* écran de pause (durée limite) : le Retour ne le contourne pas */
      var bk=document.getElementById('bk');
      if(vis(bk)){bk.click();return}
      var w3=document.getElementById('w3home');if(vis(w3)){w3.click();return}
      var home=document.getElementById('homeBtn');
      if(v!=='hub'&&v!=='profiles'&&vis(home)){home.click();return}
      App.minimizeApp();
    });
    App.addListener('appStateChange',function(s){
      if(s&&s.isActive)return;
      try{var pb=document.getElementById('kpz');if(vis(pb)&&/Pause/.test(pb.textContent))pb.click()}catch(e){}
      try{window.speechSynthesis&&speechSynthesis.cancel()}catch(e){}
      try{window.BOBO_APP&&BOBO_APP.stopListen()}catch(e){}
    });
  }
})();
