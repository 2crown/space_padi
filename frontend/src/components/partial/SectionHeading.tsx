
const SectionHeading = ({text, className}:{text:string, className:string}) => {
    return (
        <div className={`${className} w-full font-bold flex justify-start`}>
            <span className="pt-1"><span className='text-[3rem] h-1 w-4 pb-6 font-bold' /></span>
            <h1 className="flex font-bold capitalize text-base md:text-lg lg:text-xl">
                {text}
            </h1>
        </div>
    )
}

export default SectionHeading