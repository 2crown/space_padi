import { LocateIcon, Mail, Phone } from "lucide-react";
import SocialMedia from "../partial/SocialMedia";

const iconMap = {
  mobile: Phone,
  location: LocateIcon,
  email: Mail,
};

type Detail = {
  text: string;
  type: string;
};

const contactDetails = [
  {
    text: "12, Aba Road, Port Harcourt",
    type: "location",
  },

  {
    text: `+2347038032454,
              +2340945950212`,
    type: "mobile",
  },

  {
    text: "korent@gmail.com",
    type: "",
  },
];

const ContactDetails = () => {
  return (
    <div className="grid grid-rows-[auto_1fr] gap-4">
      <div className="">
        <h1 className="text-white/90 text-medium uppercase w-max pb-4">
          address information
        </h1>
      </div>
      <div className="flex flex-col justify-between">
        <div className="flex flex-col justify-center gap-4">
          {contactDetails.map((detail, i) => (
            <Card key={i} detail={detail} index={i} />
          ))}
        </div>
        <div className="mt-4">
          <SocialMedia x="" />
        </div>
      </div>
    </div>
  );
};

export default ContactDetails;

const Card = ({ detail, index }: { detail: Detail; index: number }) => {
  const { text } = detail;

  const icon = index == 0 ? "location" : index == 1 ? "mobile" : "email";

  const Icon = iconMap[icon];

  return (
    <div className="flex gap-2">
      <span className="">
        {Icon ? <Icon className="text-orange-400 h-4 w-4" /> : null}
      </span>
      <p className="text-white/60 text-sm">{text}</p>
    </div>
  );
};
