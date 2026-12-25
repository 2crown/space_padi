import Image from "next/image";
import SectionWrapper from "../partial/SectionWrapper";
import SectionHeading from "../partial/SectionHeading";
import Facts from "./Facts";

const WhatWeDo = () => {
  return (
    <SectionWrapper className="bg-white/70 ">
      <SectionHeading className="mb-12" text="What We Offer" />
      <div className="grid grid-cols-1 md:grid-cols-3">
        <div className="col-span-1 p-4 flex justify-center items-center">
          <Image
            src={"/images/home1.jpg"}
            alt="home"
            height={100}
            width={200}
            sizes="250"
            className="rounded-3xl aspect-square"
          />
        </div>
        <div className="col-span-2 grid gap-4 px-4 md:px-8 lg:px-16">
          <h3 className="text-2xl md:4xl font-medium text-black/90">
            We link you with accommodation that suits your preferences and a
            person to share it with.
          </h3>
          <div className="">
            <p className="text-gray-600">
              {" "}
              With our sophisticated matching algorithm, you can be matched with
              suitable homes or office apartments in your preferred location.
              Also, you can be matched with a perfect person to share your space
              and rent with, and therefore cut your rent by more than 50%.
            </p>
            <p className="text-gray-600">
              Trusted by 10,000+ students across 50+ universities, you too can
              use KoRent to find your perfect co-living match and save up to 60%
              on rent.
            </p>
          </div>
          <Facts />
        </div>
      </div>
    </SectionWrapper>
  );
};

export default WhatWeDo;
