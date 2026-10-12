import {CATALOGUE_FALLBACK,type Category} from './data';
export async function getCatalogue():Promise<{categories:Category[];connected:boolean}>{try{const r=await fetch('/api/backend/api/catalogue',{cache:'no-store'});if(!r.ok)throw Error('Catalogue unavailable');const j=await r.json();return {categories:j.categories,connected:true}}catch{return {categories:CATALOGUE_FALLBACK,connected:false}}}
