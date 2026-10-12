/** Route selectors are planning choices, not live route, customs or freight confirmation. */
export type RouteName='Import'|'Buy Local'|'Export'|'Supply'|'Contract';
export type Mode='Sea'|'Air'|'Road';
export type RouteDetails={origin_country:string;origin_place:string;destination_country:string;destination_terminal:string;mode:Mode;delivery_city:string};
export const KENYA_GATEWAYS:{name:string;mode:Mode}[]=[
{name:'Port of Mombasa',mode:'Sea'}, {name:'Port of Lamu',mode:'Sea'},
{name:'JKIA — Nairobi',mode:'Air'}, {name:'Moi International Airport — Mombasa',mode:'Air'}, {name:'Eldoret International Airport',mode:'Air'},
{name:'Malaba border',mode:'Road'}, {name:'Busia border',mode:'Road'}, {name:'Namanga border',mode:'Road'}, {name:'Moyale border',mode:'Road'}, {name:'Taveta border',mode:'Road'}, {name:'Lunga Lunga border',mode:'Road'}, {name:'Isebania border',mode:'Road'}
];
export const GLOBAL_TRADE_ORIGINS:Record<string,string[]>={
'China':['Shanghai','Shenzhen','Ningbo-Zhoushan','Guangzhou','Qingdao'],
'India':['Nhava Sheva / JNPT','Mundra','Chennai','Mumbai'],
'United Arab Emirates':['Jebel Ali — Dubai','Abu Dhabi','Sharjah'],
'Turkey':['Istanbul','Mersin','Izmir'],
'Japan':['Yokohama','Kobe','Osaka'],
'United Kingdom':['Felixstowe','Southampton','London Gateway'],
'United States':['Los Angeles','Long Beach','New York / New Jersey'],
'Saudi Arabia':['Jeddah Islamic Port','King Abdulaziz Port — Dammam'],
'South Africa':['Durban','Cape Town','Gqeberha'],
'Egypt':['Alexandria','Port Said'],
'Germany':['Hamburg','Bremerhaven'],
'Netherlands':['Rotterdam','Amsterdam'],
'Vietnam':['Hai Phong','Ho Chi Minh City'],
'Malaysia':['Port Klang','Tanjung Pelepas'],
'South Korea':['Busan','Incheon'],
'Thailand':['Laem Chabang','Bangkok'],
'Indonesia':['Tanjung Priok — Jakarta','Tanjung Perak — Surabaya'],
'Pakistan':['Karachi','Port Qasim'],
'Uganda':['Kampala','Jinja','Malaba border'],
'Tanzania':['Dar es Salaam','Arusha','Tanga'],
'Rwanda':['Kigali'],
'Ethiopia':['Addis Ababa','Moyale border'],
'Singapore':['Port of Singapore'],
'France':['Le Havre','Marseille'],
'Italy':['Genoa','Trieste'],
'Belgium':['Antwerp-Bruges'],
'Australia':['Sydney','Melbourne'],
'Other — specify during verification':['Subject to manual review']
};
export const TRADE_COUNTRIES=Object.keys(GLOBAL_TRADE_ORIGINS);
export const KENYA_CITIES=['Nairobi','Mombasa','Kisumu','Nakuru','Eldoret','Thika','Kiambu','Machakos','Nyeri','Meru','Embu','Malindi','Kitale','Kericho','Kakamega','Garissa','Other — specify later'];
export const ROUTE_EXPLANATIONS:{name:RouteName;heading:string;audience:string;description:string}[]=[
{name:'Import',heading:'Bring goods into Kenya',audience:'Shops, wholesalers, manufacturers and other importers',description:'Choose the source country and origin location, a Kenyan entry gateway, and the final Kenyan delivery city. Find compatible procurement opportunities.'},
{name:'Buy Local',heading:'Source within Kenya',audience:'Retailers, schools, restaurants, contractors and institutions',description:'Choose products supplied in Kenya, the delivery county or city and whether you want to buy alone or in a pool.'},
{name:'Export',heading:'Supply customers abroad',audience:'Kenyan producers, manufacturers, cooperatives and exporters',description:'Choose the Kenyan export gateway and the destination country and receiving port or city. Trade and compliance partners handle the actual export.'},
{name:'Supply',heading:'Offer your supply capacity',audience:'Distributors, manufacturers, farmers, wholesalers and service providers',description:'Select goods, product standards and territory. Qualified commercial requirements can be matched to your capability after verification.'},
{name:'Contract',heading:'Fulfil awarded contracts',audience:'Contractors and businesses with genuine orders or LPOs',description:'Describe the category and value of an existing contract. Seek sourcing support or referral for independent financing assessment.'}
];
export function initialRouteDetails():RouteDetails{return {origin_country:'China',origin_place:'Shanghai',destination_country:'Kenya',destination_terminal:'Port of Mombasa',mode:'Sea',delivery_city:'Nairobi'}};

export function routeDefaults(route:RouteName):RouteDetails{const d=initialRouteDetails();if(route==='Export')return {...d,origin_country:'Kenya',origin_place:'Port of Mombasa',destination_country:'China',destination_terminal:'Shanghai'};return d;}

export function modeAllowed(country:string,mode:Mode){return mode!=='Road'||['Uganda','Tanzania','Rwanda','Ethiopia'].includes(country)};
