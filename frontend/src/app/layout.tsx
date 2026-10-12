import type {Metadata} from "next";
import "./globals.css";
import Header from "@/components/Header";
import Footer from "@/components/Footer";
import ScrollControls from "@/components/ScrollControls";

export const metadata:Metadata={
 title:{default:"TradePool Global | Trade together. Reach further.",template:"%s | TradePool"},
 description:"TradePool Global helps businesses choose goods, find suitable group purchasing pools, create new pools, and follow their private requests in one place. No live banking integrations.",
 robots:{index:false,follow:false},
};
export default function RootLayout({children}:{children:React.ReactNode}) {
 return <html lang="en"><body><a href="#main-content" className="sr-only focus:not-sr-only focus:fixed focus:top-4 focus:left-4 focus:z-[90] focus:bg-white focus:p-3 focus:rounded-xl">Skip to content</a><Header/><div id="main-content">{children}</div><Footer/><ScrollControls/></body></html>;
}
