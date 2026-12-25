import Link from "next/link"




const Menu = () => {
    const items = [
        {
            text: 'Home',
            link: '/'
        },
        {
            text: 'About',
            link: '/about'
        },
        {
            text: 'Contact',
            link: '/contact'
        },
        {
            text: 'Login',
            link: '/login'
        },
        {
            text: 'Join',
            link: '/register'
        },
     
        {
            text: 'How It Works',
            link: '/how_it_works'
        },
       
        {
            text: 'Policy',
            link: '/policy'
        },
        {
            text: 'Privacy',
            link: '/privacy'
        }
    ]
    return (
        <div className="flex flex-col gap-4">
            <div className="">
                <h1 className="uppercase w-max text-lg font-medium pb-4">
                    Menu
                </h1>
            </div>

            <div className="flex flex-col gap-1">
                {
                    items.map(({ text, link }, i) => (

                        <Link key={i} href={link} className="text-sm w-max border-b border-transparent hover:border-orange-500">
                            {text}
                        </Link>

                    ))
                }
            </div>
        </div>
    )
}

export default Menu