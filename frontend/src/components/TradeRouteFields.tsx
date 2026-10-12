"use client";
import {useEffect} from 'react';
import {GLOBAL_TRADE_ORIGINS,KENYA_GATEWAYS,KENYA_CITIES,TRADE_COUNTRIES,modeAllowed,type RouteDetails,type RouteName,type Mode} from '@/lib/trade-routes';
export default function TradeRouteFields({route,value,onChange}:{route:RouteName;value:RouteDetails;onChange:(v:RouteDetails)=>void}){
  const change=(patch:Partial<RouteDetails>)=>onChange({...value,...patch});
  const international=route==='Import'||route==='Export';
  const globalCountry=route==='Import'?value.origin_country:value.destination_country;
  const locations=GLOBAL_TRADE_ORIGINS[globalCountry]||[];
  const gatewayList=KENYA_GATEWAYS.filter(p=>p.mode===value.mode);
  useEffect(()=>{if(!international)return;const next:Partial<RouteDetails>={};if(!locations.includes(route==='Import'?value.origin_place:value.destination_terminal)){
    if(route==='Import')next.origin_place=locations[0]||'Subject to review';else next.destination_terminal=locations[0]||'Subject to review';}
    if(route==='Import'&&!gatewayList.some(p=>p.name===value.destination_terminal))next.destination_terminal=gatewayList[0]?.name||'Subject to review';
    if(route==='Export'&&!gatewayList.some(p=>p.name===value.origin_place))next.origin_place=gatewayList[0]?.name||'Subject to review';
    if(Object.keys(next).length)onChange({...value,...next});
  },[route,globalCountry,value.mode]);
  return <fieldset className="grid sm:grid-cols-2 gap-4 border border-[#d8dce9] rounded-2xl p-5"><legend className="text-sm font-bold px-2">{international?'International shipping route':'Where should this trade take place?'}</legend>
  {international&&<>
    <label className="field-label sm:col-span-2">Transport route<select className="input-base mt-2" value={value.mode} onChange={e=>change({mode:e.target.value as Mode})}>{(['Sea','Air','Road'] as Mode[]).map(m=><option key={m} disabled={!modeAllowed(globalCountry,m)}>{m}{!modeAllowed(globalCountry,m)?' — not suitable for this corridor':''}</option>)}</select></label>
    <label className="field-label">Country of origin<select disabled={route==='Export'} value={route==='Export'?'Kenya':value.origin_country} className="input-base mt-2" onChange={e=>change({origin_country:e.target.value,origin_place:(GLOBAL_TRADE_ORIGINS[e.target.value]||[])[0]||'Subject to review',mode:'Sea'})}>{(route==='Export'?['Kenya']:TRADE_COUNTRIES).map(c=><option key={c}>{c}</option>)}</select></label>
    <label className="field-label">{route==='Import'?'Origin place / loading point':'Departure gateway in Kenya'}<select className="input-base mt-2" value={value.origin_place} onChange={e=>change({origin_place:e.target.value})}>{(route==='Import'?locations:gatewayList.map(x=>x.name)).map(c=><option key={c}>{c}</option>)}</select></label>
    <label className="field-label">Destination country<select disabled={route==='Import'} className="input-base mt-2" value={route==='Import'?'Kenya':value.destination_country} onChange={e=>change({destination_country:e.target.value,destination_terminal:(GLOBAL_TRADE_ORIGINS[e.target.value]||[])[0]||'Subject to review',mode:'Sea'})}>{(route==='Import'?['Kenya']:TRADE_COUNTRIES).map(c=><option key={c}>{c}</option>)}</select></label>
    <label className="field-label">{route==='Import'?'Entry gateway into Kenya':'Receiving port / place abroad'}<select className="input-base mt-2" value={value.destination_terminal} onChange={e=>change({destination_terminal:e.target.value})}>{(route==='Import'?gatewayList.map(x=>x.name):locations).map(c=><option key={c}>{c}</option>)}</select></label>
  </>}
  <label className="field-label sm:col-span-2">{route==='Export'?'Kenyan collection / origin city':route==='Import'?'Final delivery city in Kenya':'Trading / delivery city in Kenya'}<select className="input-base mt-2" value={value.delivery_city} onChange={e=>change({delivery_city:e.target.value})}>{KENYA_CITIES.map(c=><option key={c}>{c}</option>)}</select></label>
  {international&&<p className="sm:col-span-2 text-xs text-muted leading-6">Location choices are planning inputs, not confirmed shipping schedules, licensed clearance facilities, port access or product approvals. A freight/customs professional must validate the route before an order.</p>}
  </fieldset>;
}
