import Image from 'next/image';
const catalog:Record<string,string>={
 'electronics-ict':'electronics','electrical-solar':'electrical','electrical-power':'electrical',
 'motor-vehicle-spares':'spares','tyres-automotive':'tyres','hardware-construction':'hardware',
 'machinery-industrial':'machinery','food-fmcg':'fmcg','agricultural-inputs':'agriculture',
 'agricultural-produce':'produce','fashion-textiles':'fashion','furniture-interiors':'furniture',
 'packaging-printing':'packaging','beauty-personal-care':'beauty','healthcare-medical':'healthcare',
 'hospitality-catering':'hospitality','school-office':'school','water-sanitation':'water',
 'security-safety':'safety','logistics-storage':'logistics','chemicals-manufacturing-inputs':'chemicals',
 'energy-fuel':'energy','services-contract-inputs':'construction-services','other-not-listed':'packaging',
};
export default function ProductPhoto({category='electronics-ict',className='',priority=false}:{category?:string;className?:string;priority?:boolean}){
 return <div className={`relative overflow-hidden bg-[#eaece8] ${className}`}>
   <Image src={`/images/${catalog[category]||'electronics'}.webp`} alt={`${category.replaceAll('-',' ')} product photography`} fill priority={priority} sizes="(max-width: 768px) 90vw, 450px" className="object-cover transition-transform duration-700 group-hover:scale-[1.06]"/>
 </div>;
}
