export type Product = {slug:string; name:string; unit:string; specifications:string[]};
export type Category = {slug:string; name:string; icon:string; regulated:boolean; description?:string; products:Product[]};
export type Pool = {reference:string; title:string; route:string; category_slug:string; product_slug:string; origin:string; destination:string; target_kes:number; committed_kes:number; min_kes:number; anonymous_count:number; days_remaining:number; status:string; disclaimer?:string};
export type Funding = "self"|"partial"|"bank";
export type Route = "Buy Local"|"Import"|"Export"|"Supply"|"Contract";
export const formatKES=(value:number)=>`KSh ${Math.round(value).toLocaleString("en-KE")}`;
export const slugify=(value:string)=>value.toLowerCase().replace(/[^a-z0-9]+/g,"-").replace(/^-|-$/g,"");
export const CATALOGUE_FALLBACK: Category[] = [
  {slug:"electronics-ict",name:"Electronics & ICT",icon:"smartphone",regulated:false,products:["Smartphones","Laptops","Phone accessories","USB-C chargers","CCTV cameras","Networking equipment"].map(name=>({name,slug:slugify(name),unit:"pieces",specifications:["Grade","Model","Warranty","Certification"]}))},
  {slug:"motor-vehicle-spares",name:"Motor Vehicle Spares",icon:"wrench",regulated:false,products:["Engine parts","Brake pads","Filters","Suspension parts","Motorcycle spares"].map(name=>({name,slug:slugify(name),unit:"pieces",specifications:["Vehicle compatibility","Grade","Model"]}))},
  {slug:"hardware-construction",name:"Hardware & Construction",icon:"hammer",regulated:false,products:["Cement","Steel reinforcement","Roofing sheets","Fasteners","Ceramic tiles"].map(name=>({name,slug:slugify(name),unit:"tonnes",specifications:["Grade","Dimensions","Specification"]}))},
  {slug:"food-fmcg",name:"Food & FMCG",icon:"shopping-basket",regulated:false,products:["Cooking oil","Rice","Sugar","Cleaning detergents"].map(name=>({name,slug:slugify(name),unit:"cartons",specifications:["Grade","Packaging","Quantity"]}))},
  {slug:"other-not-listed",name:"Other / Not Listed",icon:"circle-help",regulated:true,products:[{name:"Other — requires review",slug:"other-requires-review",unit:"varies",specifications:["Description (required)"]}]}
];
export const ROADMAP=["Choose route & product", "Select financing method", "Complete verification (future)", "Find matching pool or wait", "Accept full quotation", "Fund through authorised bank", "Contract independent suppliers", "Track goods to delivery"];
