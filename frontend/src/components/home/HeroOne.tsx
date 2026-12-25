import Link from "next/link"
import { ArrowRight } from "lucide-react"
import Image from "next/image"


const HeroOne = () => {
  return (
    <div className="w-full sm:h-72 lg:h-128 shadow-sm relative text-white rounded-t-[1.5rem]">
      <div className="w-full rounded-t-[1.5rem] h-full absolute top-0 bottom-0 right-0 left-0 bg-[rgba(4,4,121,0.6)]"></div>
      <Image src={'/images/landing-bg.jpg'} alt="hero" width={250} height={350} sizes="500"
      className="w-full h-full z-0 rounded-t-[1.5rem]"/>
      <div className="absolute right-0 left-0 top-0 bottom-0 z-10 w-full h-full rounded-t-[1.5rem] flex flex-col gap-11 pt-10 bg-mybluetwo/80 items-center">
        <div className="px-4 md:px-8 flex flex-col gap-2 items-center w-full">
          <h1 className="text-sm md:text-xl lg:text-3xl font-bold">The easiest and safest way to find rooms and roommates.</h1>
          <h3 className="text-xs md:text-base">Save more than 50% on your rent</h3>
        </div>
        <div className="group flex gap-2">
          <Link href={'/register'} className="flex items-center text-xl font-medium border-b border-current gap-x-4 py-2 
        transition-all duration-300 group hover:pl-4 hover:pr-1">Join Free</Link>
          <span className="pt-3 font-bold w-max">
            <ArrowRight className="transition-all group-hover:ml-2 duration-300 h-8 w-18" />
          </span>

        </div>
      </div>

    </div>

  )
}

export default HeroOne