import Link from "next/link";

import Nav from "../partial/Nav";
import { Button } from "../ui/button";

const HeaderComponent = () => {
  return (
    <header className="w-full grid text-white gap-2 relative">
      <div className="flex justify-between w-full pt-4">
        <Link href={"/"} className="flex gap-2">
          <div className="">
            <span className="text-lg md:text-2xl font-semibold md:font-bold text-white">
              Space Padi
            </span>
          </div>
        </Link>
        <Nav />
        <div className="gap-4 flex">
          <Link href={"/register"} className="cursor-pointer">
            <Button className="px-4 py-5 text-base cursor-pointer">Register</Button>
          </Link>
          <Link
            href={"/login"}
            className="hidden md:block px-4 py-1 border-2 border-white hover:scale-105 rounded-sm h-max"
          >
            Login
          </Link>
        </div>
      </div>
  
    </header>
  );
};

export default HeaderComponent;
