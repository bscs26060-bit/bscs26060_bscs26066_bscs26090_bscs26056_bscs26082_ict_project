import os
import json
import math
import requests
from flask import Flask, request, redirect, url_for, session, jsonify, render_template_string

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-development-secret")
USERNAME = os.environ.get("APP_USERNAME", "shaheer")
PASSWORD = os.environ.get("APP_PASSWORD", "shaheer123")
HEADERS = {"User-Agent": "ERGS-ICT-University-Project/2.0 (educational demo)"}

LOGIN_HTML = r"""<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>ERGS Login</title><style>
*{box-sizing:border-box}body{margin:0;min-height:100vh;display:grid;place-items:center;font-family:Arial,sans-serif;background:linear-gradient(135deg,#789bd4,#173e76);color:#fff}.login{width:min(370px,91vw);padding:36px 30px;border-radius:25px;background:#153e70a8;box-shadow:0 18px 45px #102d5666;border:1px solid #ffffff35}h1{text-align:center;font-size:23px;margin:0 0 28px;letter-spacing:1px}input{width:100%;padding:14px;margin:9px 0;border-radius:10px;border:1px solid #d9e8ff;background:#ffffff18;color:#fff;outline:none}input::placeholder{color:#e3edff}button{width:100%;padding:13px;margin-top:16px;border:0;border-radius:24px;background:#d8edff;color:#17477e;font-weight:bold;font-size:16px;cursor:pointer}.error{background:#ffdddd;color:#842020;padding:10px;border-radius:8px;text-align:center}.small{text-align:center;color:#e0ebff;font-size:12px;margin-top:18px}</style></head><body><form class="login" method="POST"><h1>ERGS MEMBER LOGIN</h1>{% if error %}<div class="error">{{ error }}</div>{% endif %}<input name="username" placeholder="USERNAME" required autocomplete="username"><input name="password" type="password" placeholder="PASSWORD" required autocomplete="current-password"><button type="submit">LOGIN</button><div class="small">Emergency Route & Green Signal System</div></form></body></html>"""

DASHBOARD_HTML = r"""<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>ERGS Emergency Dashboard</title>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"><style>
*{box-sizing:border-box}body{margin:0;font-family:Arial,sans-serif;background:#eef3f9;color:#172b46}header{background:#123c70;color:white;padding:16px 23px;display:flex;justify-content:space-between;align-items:center;gap:12px}header a{color:white;text-decoration:none;background:#28598e;padding:9px 13px;border-radius:8px}main{max-width:1450px;margin:20px auto;padding:0 15px}.layout{display:grid;grid-template-columns:minmax(320px,390px) 1fr;gap:16px}.panel{background:white;border-radius:14px;padding:16px;box-shadow:0 5px 20px #18385b14;margin-bottom:15px}.panel h2,.panel h3{margin:0 0 12px}.muted{color:#63758b;font-size:13px;line-height:1.45}.searchwrap{position:relative}.searchwrap input{width:100%;padding:13px;border:1px solid #bdcadd;border-radius:9px;font-size:15px}.suggestions{position:absolute;z-index:1000;top:47px;left:0;right:0;background:white;border:1px solid #d5deea;border-radius:9px;box-shadow:0 8px 24px #17385b25;max-height:260px;overflow:auto;display:none}.suggestion{padding:11px 12px;border-bottom:1px solid #edf1f6;cursor:pointer;font-size:13px}.suggestion:hover{background:#edf5ff}.actions{display:flex;gap:8px;flex-wrap:wrap;margin-top:10px}button{border:0;border-radius:8px;padding:11px 13px;background:#1768b3;color:white;font-weight:bold;cursor:pointer}.secondary{background:#e4eef9;color:#174a7c}.stats{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin-top:13px}.stat{background:#f0f6fc;padding:11px;border-radius:9px;font-size:12px;color:#526982}.stat b{display:block;font-size:19px;color:#145b9b;margin-top:5px}#map{height:640px;border-radius:12px;z-index:1}.status{padding:10px;background:#f2f7fc;border-radius:8px;margin-top:10px;font-size:13px;min-height:38px}.notice{font-size:12px;color:#805817;background:#fff5dc;padding:11px;border-radius:8px;margin-top:10px;line-height:1.4}.list{max-height:235px;overflow:auto}.item{padding:9px 2px;border-bottom:1px solid #e9eef4;font-size:13px;line-height:1.45}.green{color:#087b36;font-weight:bold}.directions{max-height:230px;overflow:auto}.pill{display:inline-block;background:#e6f4eb;color:#087b36;border-radius:20px;padding:3px 8px;font-size:11px;font-weight:bold}.legend{font-size:12px;color:#526982;line-height:1.8;margin-top:8px}.leaflet-tooltip.place-label{font-weight:bold;font-size:12px;color:#1c2d40;background:#fff;border:1px solid #cbd7e5;box-shadow:0 1px 5px #0002}.leaflet-popup-content{line-height:1.5}.ambulance-marker{font-size:25px;text-align:center;line-height:30px;background:#fff;border:2px solid #1768b3;border-radius:50%;box-shadow:0 2px 7px #0004}@media(max-width:950px){.layout{grid-template-columns:1fr}#map{height:480px}}@media(max-width:560px){header{padding:13px;font-size:14px}#map{height:420px}.stats{grid-template-columns:1fr 1fr}}
</style></head><body><header><strong>🚑 ERGS | Emergency Route & Green Signal System</strong><a href="/logout">Logout</a></header><main><div class="layout"><aside>
<section class="panel"><h2>Emergency navigation</h2><p class="muted">Use your location, search a hospital or place, and choose a suggestion.</p><div class="searchwrap"><input id="destination" placeholder="Search hospital, street or place..." autocomplete="off"><div id="suggestions" class="suggestions"></div></div><div class="actions"><button onclick="useLocation()">Use my location</button><button class="secondary" onclick="findRoute()">Find route</button><button class="secondary" onclick="loadHospitals()">Hospitals nearby</button><button id="simulateBtn" class="secondary" onclick="startSimulation()" disabled>▶ Start green-signal simulation</button></div><div id="message" class="status">Getting ready. Allow location permission to begin.</div><div class="stats"><div class="stat">Route distance<b id="distance">--</b></div><div class="stat">Estimated duration<b id="duration">--</b></div><div class="stat">Hospitals found<b id="hospitalCount">--</b></div><div class="stat">Signals on route<b id="signalCount">--</b></div></div><div class="legend">🔵 Current location &nbsp; 🏥 Hospital &nbsp; 🔴 Route &nbsp; 🟢 Simulated green-priority signal</div><div class="notice"><b>Safety notice:</b> Green status is a visual classroom simulation only. The website does not connect to, command, or change real traffic lights. Actual signal priority requires approval and certified traffic-control integration.</div></section>
<section class="panel"><h3>Hospitals in your area</h3><p class="muted">Hospitals mapped in OpenStreetMap within approximately 15 km of your current location. This is not guaranteed to be a complete official register.</p><div id="hospitalList" class="list muted">Use your location, then select “Hospitals nearby”.</div></section>
<section class="panel"><h3>Traffic signals on selected route</h3><p class="muted">Mapped signals close to the route are listed. Start the simulation to turn each signal green as the ambulance approaches, then restore it to normal after the ambulance passes.</p><div id="signalList" class="list muted">Calculate a route to inspect its mapped signals.</div></section>
<section class="panel"><h3>Turn-by-turn route</h3><div id="directions" class="directions muted">Directions will appear after route calculation.</div></section></aside>
<section class="panel"><div id="map"></div><p class="muted">Map data © OpenStreetMap contributors · OpenStreetMap standard tiles · This is an educational navigation prototype, not a certified emergency dispatch or navigation service.</p></section></div></main>
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script><script>
const map=L.map('map').setView([31.5204,74.3587],12);
const base=L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:19,attribution:'&copy; OpenStreetMap contributors'}).addTo(map);
let start=null,startMarker=null,destinationMarker=null,routeLayer=null,signalLayer=null,hospitalLayer=null,chosenPlace=null,suggestTimer=null,lastSuggest=0,routeCoords=[],routeSignals=[],vehicleMarker=null,simulationTimer=null,routeProgress=0;
function msg(t){document.getElementById('message').textContent=t;}
function useLocation(){if(!navigator.geolocation){msg('Geolocation is not supported by this browser.');return;}msg('Requesting your location...');navigator.geolocation.getCurrentPosition(async p=>{start=[p.coords.latitude,p.coords.longitude];if(startMarker)map.removeLayer(startMarker);startMarker=L.marker(start).addTo(map).bindPopup('<b>Your current location</b>').openPopup();map.setView(start,15);msg('Your location is ready. Search for a hospital or place.');await loadHospitals();},()=>msg('Location unavailable. Allow location permission or try another browser.'),{enableHighAccuracy:true,timeout:15000});}
function showSuggestions(features){const box=document.getElementById('suggestions');box.innerHTML='';if(!features.length){box.style.display='none';return;}features.forEach(f=>{const p=f.properties||{},c=f.geometry.coordinates;const label=[p.name,p.street,p.district,p.city,p.state,p.country].filter(Boolean).join(', ')||'Unnamed place';const div=document.createElement('div');div.className='suggestion';div.textContent=label;div.onclick=()=>{chosenPlace={lat:c[1],lon:c[0],name:label};document.getElementById('destination').value=label;box.style.display='none';map.setView([c[1],c[0]],16);};box.appendChild(div);});box.style.display='block';}
document.getElementById('destination').addEventListener('input',()=>{clearTimeout(suggestTimer);chosenPlace=null;const q=document.getElementById('destination').value.trim();if(q.length<3){showSuggestions([]);return;}suggestTimer=setTimeout(()=>getSuggestions(q),1000);});
async function getSuggestions(q){try{const params=new URLSearchParams({q,limit:6});if(start){params.set('lat',start[0]);params.set('lon',start[1]);}const r=await fetch('/api/suggest?'+params);const d=await r.json();if(r.ok)showSuggestions(d.features||[]);}catch(e){showSuggestions([]);}}
document.addEventListener('click',e=>{if(!e.target.closest('.searchwrap'))document.getElementById('suggestions').style.display='none';});
async function resolveDestination(){if(chosenPlace)return chosenPlace;const q=document.getElementById('destination').value.trim();if(!q)throw new Error('Enter a hospital or destination first.');const r=await fetch('/api/suggest?q='+encodeURIComponent(q)+(start?'&lat='+start[0]+'&lon='+start[1]:''));const d=await r.json();if(!r.ok||!d.features||!d.features.length)throw new Error('Destination not found. Try selecting a suggestion.');const f=d.features[0],c=f.geometry.coordinates,p=f.properties||{};return {lat:c[1],lon:c[0],name:[p.name,p.city,p.state,p.country].filter(Boolean).join(', ')||q};}
async function findRoute(){if(!start){msg('First use your current location and allow browser location access.');return;}msg('Finding destination and calculating road route...');try{const dest=await resolveDestination();const r=await fetch('/api/route?start='+start.join(',')+'&end='+[dest.lat,dest.lon].join(','));const d=await r.json();if(!r.ok)throw new Error(d.error||'Could not calculate route.');const route=d.routes[0];if(routeLayer)map.removeLayer(routeLayer);if(destinationMarker)map.removeLayer(destinationMarker);if(hospitalLayer){map.removeLayer(hospitalLayer);hospitalLayer=null;}destinationMarker=L.marker([dest.lat,dest.lon]).addTo(map).bindPopup('<b>Selected destination</b><br>'+escapeHtml(dest.name));routeLayer=L.geoJSON(route.geometry,{style:{color:'#df3434',weight:7,opacity:.9}}).addTo(map);map.fitBounds(routeLayer.getBounds(),{padding:[35,35]});document.getElementById('distance').textContent=(route.distance/1000).toFixed(2)+' km';document.getElementById('duration').textContent=Math.round(route.duration/60)+' min*';msg('Route calculated. *Estimated road-network time; live traffic is not included.');renderDirections(route);routeCoords=route.geometry.coordinates;document.getElementById('simulateBtn').disabled=false;await loadSignals(routeCoords);}catch(e){msg(e.message);}}
function renderDirections(route){const box=document.getElementById('directions');box.innerHTML='';const steps=(route.legs||[]).flatMap(l=>l.steps||[]);if(!steps.length){box.textContent='No turn-by-turn steps were returned.';return;}steps.forEach((s,i)=>{const name=s.name||'Unnamed road';const type=s.maneuver?.type||'continue';const mod=s.maneuver?.modifier||'';const dist=s.distance<1000?Math.round(s.distance)+' m':(s.distance/1000).toFixed(1)+' km';const row=document.createElement('div');row.className='item';row.textContent=(i+1)+'. '+type+(mod?' '+mod:'')+' onto '+name+' — '+dist;box.appendChild(row);});}
async function loadHospitals(){if(!start){msg('Get your location first to search nearby hospitals.');return;}msg('Loading mapped hospitals around your location...');try{const r=await fetch('/api/hospitals?lat='+start[0]+'&lon='+start[1]+'&radius=15000');const d=await r.json();if(!r.ok)throw new Error(d.error||'Hospital data unavailable.');const list=document.getElementById('hospitalList');list.innerHTML='';(d.hospitals||[]).forEach((h,i)=>{const row=document.createElement('div');row.className='item';row.textContent=(i+1)+'. '+h.name+(h.address?' — '+h.address:'');row.style.cursor='pointer';row.onclick=()=>{chosenPlace={lat:Number(h.lat),lon:Number(h.lon),name:h.name};document.getElementById('destination').value=h.name;document.getElementById('suggestions').style.display='none';msg('Selected '+h.name+'. Click Find route to show only this hospital as the destination.');map.setView([h.lat,h.lon],16);};list.appendChild(row);});document.getElementById('hospitalCount').textContent=d.hospitals.length;msg('Loaded '+d.hospitals.length+' nearby hospital records. Select one from the list or search for a specific hospital. Only your selected destination will be pinned on the map.');if(!d.hospitals.length)list.textContent='No hospitals were returned for this area. Try searching by name.';}catch(e){msg(e.message);document.getElementById('hospitalList').textContent=e.message;}}
function escapeHtml(s){return String(s||'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));}
async function loadSignals(coords){
 document.getElementById('signalCount').textContent='...';
 document.getElementById('signalList').textContent='Checking OpenStreetMap for traffic signals along the route...';
 if(signalLayer)map.removeLayer(signalLayer);
 routeSignals=[];
 try{
  const controller=new AbortController();
  const timer=setTimeout(()=>controller.abort(),70000);
  let r;
  try{r=await fetch('/api/signals?coords='+encodeURIComponent(JSON.stringify(coords)),{signal:controller.signal});}
  finally{clearTimeout(timer);}
  const d=await r.json();
  if(!r.ok)throw new Error(d.error||'Signal data unavailable.');
  signalLayer=L.layerGroup().addTo(map);
  const list=document.getElementById('signalList');list.innerHTML='';
  d.signals.forEach((s,i)=>{
   const signal={...s,index:i+1,state:'NORMAL',marker:null,row:null};
   const marker=L.marker([s.lat,s.lon],{icon:L.divIcon({className:'ergs-signal-icon',html:'<div style="font-size:25px;line-height:28px;text-shadow:0 1px 3px #fff">🚦</div>',iconSize:[30,30],iconAnchor:[15,15]})})
    .bindPopup('<b>Traffic signal '+(i+1)+'</b><br>'+escapeHtml(s.road_name||'Road name not mapped')+'<br><b>Status: NORMAL</b><br>Mapped signal · simulation not started');
   marker.addTo(signalLayer);signal.marker=marker;
   const row=document.createElement('div');row.className='item';
   row.innerHTML='<b>Signal '+(i+1)+'</b> <span class="pill" style="background:#edf0f4;color:#475467">NORMAL</span><br>'+
    escapeHtml(s.road_name||'Road name not mapped')+'<br><span class="muted">'+s.distance_m+' m from route · '+Math.round(s.progress_m)+' m from route start</span>';
   row.onclick=()=>{map.setView([s.lat,s.lon],18);marker.openPopup();};list.appendChild(row);signal.row=row;
   routeSignals.push(signal);
  });
  document.getElementById('signalCount').textContent=d.signals.length;
  document.getElementById('simulateBtn').disabled=d.signals.length===0;
  if(!d.signals.length)list.textContent='No mapped traffic signals were found close to this route. OpenStreetMap coverage may be incomplete; this does not mean there are no physical signals.';
  else msg('Found '+d.signals.length+' mapped traffic signal(s). They are shown at their map locations. Start the simulation to demonstrate green priority.');
 }catch(e){document.getElementById('signalCount').textContent='Unavailable';document.getElementById('signalList').textContent=(e.name==='AbortError'?'Signal lookup timed out. The public map-data servers may be busy; try again shortly.':e.message);document.getElementById('simulateBtn').disabled=true;}
}
function setSignalState(signal,state){
 signal.state=state;
 const green=state==='GREEN PRIORITY';
 signal.marker.setIcon(L.divIcon({className:'ergs-signal-icon',html:green
  ?'<div style="background:#dcfce7;border:2px solid #15803d;border-radius:9px;padding:2px 5px;font-size:22px;line-height:26px;white-space:nowrap;box-shadow:0 1px 5px #0005">🟢🚦</div>'
  :'<div style="font-size:25px;line-height:28px;text-shadow:0 1px 3px #fff">🚦</div>',
  iconSize:green?[62,34]:[30,30],iconAnchor:green?[31,17]:[15,15]}));
 const status=green?'SIMULATED GREEN':'NORMAL';
 signal.marker.setPopupContent('<b>Traffic signal '+signal.index+'</b><br>'+escapeHtml(signal.road_name||'Road name not mapped')+
  '<br><b style="color:'+(green?'#087b36':'#475467')+'">Status: '+status+'</b><br>'+
  (green?'Emergency vehicle approaching — simulated priority active':'Vehicle has passed / priority not active'));
 const pill=green?'<span class="pill">SIMULATED GREEN</span>':'<span class="pill" style="background:#edf0f4;color:#475467">NORMAL</span>';
 signal.row.innerHTML='<b>Signal '+signal.index+'</b> '+pill+'<br>'+escapeHtml(signal.road_name||'Road name not mapped')+
  '<br><span class="muted">'+signal.distance_m+' m from route · '+Math.round(signal.progress_m)+' m from route start</span>';
}
function startSimulation(){
 if(!routeCoords.length||!routeSignals.length){msg('Calculate a route with mapped signals first.');return;}
 if(simulationTimer){clearInterval(simulationTimer);simulationTimer=null;}
 if(vehicleMarker)map.removeLayer(vehicleMarker);
 routeProgress=0;
 routeSignals.forEach(s=>setSignalState(s,'NORMAL'));
 const total=routeSignals.reduce((m,s)=>Math.max(m,s.progress_m),0);
 // Use full route length supplied by the greatest signal position only as a lower bound;
 // the actual polyline length is calculated below.
 let cumulative=[0];
 for(let i=1;i<routeCoords.length;i++){
  const a=routeCoords[i-1],b=routeCoords[i],R=6371000;
  const p1=a[1]*Math.PI/180,p2=b[1]*Math.PI/180,dp=(b[1]-a[1])*Math.PI/180,dl=(b[0]-a[0])*Math.PI/180;
  const h=Math.sin(dp/2)**2+Math.cos(p1)*Math.cos(p2)*Math.sin(dl/2)**2;
  cumulative.push(cumulative[i-1]+2*R*Math.asin(Math.sqrt(h)));
 }
 const length=cumulative[cumulative.length-1]||1;
 const line=L.polyline(routeCoords.map(c=>[c[1],c[0]]));
 function coordAt(m){
  let i=1;while(i<cumulative.length-1&&cumulative[i]<m)i++;
  const seg=cumulative[i]-cumulative[i-1],t=seg?Math.max(0,Math.min(1,(m-cumulative[i-1])/seg)):0;
  return [routeCoords[i-1][1]+(routeCoords[i][1]-routeCoords[i-1][1])*t,
          routeCoords[i-1][0]+(routeCoords[i][0]-routeCoords[i-1][0])*t];
 }
 let progress=0;
 const first=coordAt(0);
 vehicleMarker=L.marker(first,{icon:L.divIcon({className:'ambulance-marker',html:'🚑',iconSize:[30,30],iconAnchor:[15,15]})}).addTo(map).bindPopup('Emergency vehicle (simulation)');
 msg('Simulation started: signals turn green as the ambulance approaches, then return to normal after it passes.');
 document.getElementById('simulateBtn').textContent='↻ Restart simulation';
 simulationTimer=setInterval(()=>{
  progress+=Math.max(12,length/180);
  if(progress>length)progress=length;
  const pos=coordAt(progress);vehicleMarker.setLatLng(pos);
  routeSignals.forEach(s=>{
   const d=Number(s.progress_m)||0;
   if(progress>=d-100&&progress<=d+65){if(s.state!=='GREEN PRIORITY')setSignalState(s,'GREEN PRIORITY');}
   else if(progress>d+65){if(s.state!=='NORMAL')setSignalState(s,'NORMAL');}
  });
  if(progress>=length){
   clearInterval(simulationTimer);simulationTimer=null;
   routeSignals.forEach(s=>setSignalState(s,'NORMAL'));
   msg('Simulation complete. The emergency vehicle passed the route; all simulated signals have returned to NORMAL.');
   document.getElementById('simulateBtn').textContent='↻ Replay simulation';
  }
 },250);
}
useLocation();
</script></body></html>"""

@app.route('/', methods=['GET', 'POST'])
def login():
    # Always show the login screen at the website's home URL.
    # A successful login POST opens the protected dashboard.
    error = None
    if request.method == 'POST':
        if request.form.get('username', '') == USERNAME and request.form.get('password', '') == PASSWORD:
            session.clear()
            session['logged_in'] = True
            return redirect(url_for('dashboard'))
        error = 'Incorrect username or password.'
    return render_template_string(LOGIN_HTML, error=error)

@app.route('/dashboard')
def dashboard():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    return render_template_string(DASHBOARD_HTML)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

def authorized():
    return bool(session.get('logged_in'))

OVERPASS_ENDPOINTS = [
    'https://overpass-api.de/api/interpreter',
    'https://overpass.kumi.systems/api/interpreter',
    'https://overpass.private.coffee/api/interpreter',
    'https://overpass.nchc.org.tw/api/interpreter',
]

def overpass(query, timeout=25):
    # Public OpenStreetMap Overpass mirrors. There is no API key to rotate.
    # A successful response is cached by the caller when it is route-specific.
    last_error = None
    for endpoint in OVERPASS_ENDPOINTS:
        try:
            response = requests.post(
                endpoint,
                data={'data': query},
                headers={**HEADERS, 'Accept': 'application/json'},
                timeout=(8, timeout)
            )
            response.raise_for_status()
            payload = response.json()
            if not isinstance(payload, dict) or 'elements' not in payload:
                raise ValueError('Unexpected Overpass response')
            return payload.get('elements', [])
        except (requests.RequestException, ValueError) as exc:
            last_error = exc
    raise requests.RequestException(
        f'All public OpenStreetMap data mirrors failed: {last_error}'
    )

@app.route('/api/suggest')
def suggest():
    if not authorized(): return jsonify({'error': 'Please log in again.'}), 401
    q = request.args.get('q', '').strip()
    if len(q) < 3: return jsonify({'features': []})
    params = {'q': q, 'limit': 7, 'lang': 'en'}
    try:
        if request.args.get('lat') and request.args.get('lon'):
            params.update({'lat': request.args['lat'], 'lon': request.args['lon'], 'zoom': 13, 'location_bias_scale': 0.2})
        response = requests.get('https://photon.komoot.io/api/', params=params, headers=HEADERS, timeout=12)
        response.raise_for_status()
        return jsonify(response.json())
    except requests.RequestException:
        return jsonify({'error': 'Place suggestion service is temporarily unavailable.'}), 503

@app.route('/api/route')
def route():
    if not authorized(): return jsonify({'error': 'Please log in again.'}), 401
    try:
        start = [float(x) for x in request.args['start'].split(',')]
        end = [float(x) for x in request.args['end'].split(',')]
        if len(start) != 2 or len(end) != 2: raise ValueError()
        coords = f'{start[1]},{start[0]};{end[1]},{end[0]}'
        response = requests.get(f'https://router.project-osrm.org/route/v1/driving/{coords}', params={'overview':'full','geometries':'geojson','steps':'true','alternatives':'true'}, headers=HEADERS, timeout=25)
        response.raise_for_status(); data = response.json()
        if data.get('code') != 'Ok' or not data.get('routes'): return jsonify({'error':'No drivable route was found.'}), 404
        return jsonify(data)
    except (KeyError, ValueError): return jsonify({'error':'Invalid coordinates.'}), 400
    except requests.RequestException: return jsonify({'error':'Routing service is temporarily unavailable.'}), 503

@app.route('/api/hospitals')
def hospitals():
    if not authorized(): return jsonify({'error':'Please log in again.'}), 401
    try:
        lat, lon = float(request.args['lat']), float(request.args['lon'])
        radius = max(1000, min(int(request.args.get('radius', 15000)), 25000))
        # Search both node/way/relation hospital tags. Overpass returns centers for non-node objects.
        q = f'''[out:json][timeout:30];(
          nwr(around:{radius},{lat},{lon})["amenity"="hospital"];
          nwr(around:{radius},{lat},{lon})["healthcare"="hospital"];
        );out center tags;'''
        elements = overpass(q)
        results, seen = [], set()
        for el in elements:
            tags = el.get('tags', {})
            point = el if 'lat' in el else el.get('center', {})
            if 'lat' not in point or 'lon' not in point: continue
            key = (el.get('type'), el.get('id'))
            if key in seen: continue
            seen.add(key)
            name = tags.get('name') or tags.get('name:en') or 'Hospital (name not mapped)'
            address = ' '.join(x for x in [tags.get('addr:street'), tags.get('addr:suburb'), tags.get('addr:city')] if x)
            results.append({'name':name,'lat':point['lat'],'lon':point['lon'],'address':address,'phone':tags.get('phone',''),'website':tags.get('website','')})
        results.sort(key=lambda x: math.hypot((x['lat']-lat)*111000, (x['lon']-lon)*111000*math.cos(math.radians(lat))))
        return jsonify({'hospitals':results,'count':len(results),'radius_m':radius,'source':'OpenStreetMap via Overpass API'})
    except (KeyError, ValueError): return jsonify({'error':'Valid latitude and longitude are required.'}), 400
    except requests.RequestException: return jsonify({'error':'Hospital map data service is busy. Please try again shortly.'}), 503

# Distance from a coordinate to a route segment, using a local metre approximation.
def point_segment_distance_m(lat, lon, a, b):
    mean_lat = math.radians(lat)
    scale_x = 111320 * math.cos(mean_lat); scale_y = 110540
    px, py = lon*scale_x, lat*scale_y
    ax, ay = a[0]*scale_x, a[1]*scale_y
    bx, by = b[0]*scale_x, b[1]*scale_y
    dx, dy = bx-ax, by-ay
    if dx == 0 and dy == 0: return math.hypot(px-ax, py-ay)
    t = max(0, min(1, ((px-ax)*dx+(py-ay)*dy)/(dx*dx+dy*dy)))
    return math.hypot(px-(ax+t*dx), py-(ay+t*dy))

def route_cumulative_distances(coords):
    cumulative = [0.0]
    for i in range(1, len(coords)):
        lon1, lat1 = coords[i-1]
        lon2, lat2 = coords[i]
        r = 6371000.0
        p1, p2 = math.radians(lat1), math.radians(lat2)
        dp, dl = math.radians(lat2-lat1), math.radians(lon2-lon1)
        h = math.sin(dp/2)**2 + math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
        cumulative.append(cumulative[-1] + 2*r*math.asin(math.sqrt(h)))
    return cumulative

# Route-signal cache: successful lookups are saved locally so the same route
# does not depend on a public map-data server every time.
SIGNAL_CACHE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'traffic_signal_cache.json')

def read_signal_cache():
    try:
        with open(SIGNAL_CACHE_FILE, 'r', encoding='utf-8') as f:
            value = json.load(f)
            return value if isinstance(value, dict) else {}
    except (OSError, ValueError):
        return {}

def write_signal_cache(cache):
    try:
        temp_path = SIGNAL_CACHE_FILE + '.tmp'
        with open(temp_path, 'w', encoding='utf-8') as f:
            json.dump(cache, f, ensure_ascii=False)
        os.replace(temp_path, SIGNAL_CACHE_FILE)
    except OSError:
        # Caching is an optimization; the route lookup can still succeed without it.
        pass

def route_cache_key(coords):
    # Rounded route coordinates give a stable key without storing a huge URL.
    compact = [[round(float(p[0]), 4), round(float(p[1]), 4)] for p in coords[::max(1, len(coords)//80)]]
    if compact[-1] != [round(float(coords[-1][0]), 4), round(float(coords[-1][1]), 4)]:
        compact.append([round(float(coords[-1][0]), 4), round(float(coords[-1][1]), 4)])
    import hashlib
    return hashlib.sha256(json.dumps(compact, separators=(',', ':')).encode('utf-8')).hexdigest()

@app.route('/api/signals')
def signals():
    if not authorized():
        return jsonify({'error': 'Please log in again.'}), 401
    try:
        coords = json.loads(request.args['coords'])
        if not isinstance(coords, list) or len(coords) < 2 or len(coords) > 20000:
            raise ValueError()

        cache = read_signal_cache()
        cache_key = route_cache_key(coords)
        cached = cache.get(cache_key)
        if isinstance(cached, dict) and isinstance(cached.get('signals'), list):
            return jsonify({
                'signals': cached['signals'],
                'count': len(cached['signals']),
                'status': 'simulation_only',
                'source': 'Locally cached OpenStreetMap signal locations',
                'cached': True,
                'note': 'Cached map features; verify against current local conditions.'
            })

        cumulative = route_cumulative_distances(coords)
        total_length = cumulative[-1]
        # Sample densely along the route. Overlapping 180 m searches reduce gaps
        # between sample points and detect signals close to the actual route.
        step_m = 120.0
        target_distances = [0.0]
        d = step_m
        while d < total_length and len(target_distances) < 220:
            target_distances.append(d)
            d += step_m
        target_distances.append(total_length)

        sample_points = []
        seg = 0
        for target in target_distances:
            while seg < len(cumulative) - 2 and cumulative[seg + 1] < target:
                seg += 1
            span = cumulative[seg + 1] - cumulative[seg]
            frac = 0.0 if span == 0 else (target - cumulative[seg]) / span
            lon = float(coords[seg][0]) + frac * (float(coords[seg + 1][0]) - float(coords[seg][0]))
            lat = float(coords[seg][1]) + frac * (float(coords[seg + 1][1]) - float(coords[seg][1]))
            sample_points.append((lat, lon))

        # Include nodes and mapped signal ways. Overpass returns centers for ways.
        clauses = ''.join(
            f'nwr(around:180,{lat:.6f},{lon:.6f})["highway"="traffic_signals"];'
            for lat, lon in sample_points
        )
        query = '[out:json][timeout:25];(' + clauses + ');out center tags;'
        elements = overpass(query, timeout=30)

        found, output = set(), []
        for el in elements:
            point = el if 'lat' in el and 'lon' in el else el.get('center', {})
            lat, lon = point.get('lat'), point.get('lon')
            if lat is None or lon is None:
                continue

            nearest_distance = float('inf')
            nearest_progress = 0.0
            for i in range(len(coords) - 1):
                a, b = coords[i], coords[i + 1]
                mean_lat = math.radians(float(lat))
                sx, sy = 111320 * math.cos(mean_lat), 110540
                px, py = float(lon) * sx, float(lat) * sy
                ax, ay = float(a[0]) * sx, float(a[1]) * sy
                bx, by = float(b[0]) * sx, float(b[1]) * sy
                dx, dy = bx - ax, by - ay
                denom = dx * dx + dy * dy
                fraction = 0.0 if denom == 0 else max(
                    0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / denom)
                )
                distance = math.hypot(px - (ax + fraction * dx), py - (ay + fraction * dy))
                if distance < nearest_distance:
                    nearest_distance = distance
                    nearest_progress = cumulative[i] + fraction * (cumulative[i + 1] - cumulative[i])

            # Keep only signals very close to the selected road geometry.
            if nearest_distance > 65:
                continue
            key = f"{el.get('type', 'node')}/{el.get('id')}"
            if key in found:
                continue
            found.add(key)
            tags = el.get('tags', {})
            output.append({
                'id': key,
                'lat': float(lat),
                'lon': float(lon),
                'distance_m': round(nearest_distance),
                'progress_m': round(nearest_progress, 1),
                'road_name': tags.get('name', ''),
                'signal_type': tags.get('traffic_signals', 'traffic signal')
            })

        output.sort(key=lambda item: item['progress_m'])
        cache[cache_key] = {'signals': output}
        # Keep cache bounded.
        if len(cache) > 100:
            cache = dict(list(cache.items())[-80:])
        write_signal_cache(cache)

        return jsonify({
            'signals': output,
            'count': len(output),
            'status': 'simulation_only',
            'source': 'OpenStreetMap traffic_signals features via public Overpass mirrors',
            'cached': False,
            'note': 'Only mapped signals can be shown. This is not an official TEPA signal inventory.'
        })
    except (KeyError, ValueError, TypeError, IndexError, json.JSONDecodeError):
        return jsonify({'error': 'Invalid route coordinates.'}), 400
    except requests.RequestException as exc:
        return jsonify({
            'error': 'Traffic-signal lookup is unavailable from the public map-data mirrors right now. Try again later. Details: ' + str(exc)[:220]
        }), 503

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=True)
