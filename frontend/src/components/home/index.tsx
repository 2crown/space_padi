
import HeroOne from "./HeroOne";
import HeaderComponent from "./Header";
import HeroNavBar from "./HeroNavBar";
import WhatWeDo from "./WhatWeDo";
import Services from "./Services";
import HowItWorks from "./HowItWorks";
import CallToActions from "./CallToActions";
import AvailableToLet from "./AvailableToLet";
import TestImonials from "./TestImonials";
import FrequentlyAskedQuestions from "./FrequentlyAskedQuestions";
import MessageForm from "./MessageForm";
import Intorduction from "./Introduction";

const Home = () => {
  return (
    <div className="w-full h-full grid px-4 md:px-20 bg-[rgba(0,0,180,0.4)]">
      <HeaderComponent />
      <Intorduction />
      <div className="bg-gray-50 rounded-t-[1.5rem] p-2 md:p-6 lg:p-12  flex flex-col w-full h-full">
        <HeroOne />
        <HeroNavBar />
        <WhatWeDo />
        <Services />
        <HowItWorks />
        <MessageForm />
        <CallToActions />
        <AvailableToLet />
        <TestImonials />
        <FrequentlyAskedQuestions />
      </div>
    </div>
  );
};

export default Home;
