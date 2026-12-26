type Link = {
  title: "Home" | "Writings" | "Projects" | "About";
  href: string;
};

export const LINKS: Link[] = [
  {
    title: "Home",
    href: "/",
  },
  {
    title: "Writings",
    href: "/blog/",
  },
  {
    title: "Projects",
    href: "/projects/",
  },
  {
    title: "About",
    href: "/about/",
  },
];
