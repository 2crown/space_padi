import SectionWrapper from "../partial/SectionWrapper";
import ContactDetails from "./ContactDetails";
import SectionHeading from "../partial/SectionHeading";


const CallToActions = () => {
  return (
    <SectionWrapper className="bg-[rgba(6,6,97)] text-white">
      <SectionHeading text="Contacts" className="" />
        <div className="grid gap-8 h-full md:flex justify-between">
         
          <ContactDetails />
        </div>
    </SectionWrapper>
  );
};
export default CallToActions;
