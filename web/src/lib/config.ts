export const APP_META = {
  name: process.env.NEXT_PUBLIC_APP_NAME || "RetailMind AI",
  tagline: "AI-Powered Retail & E-Commerce Intelligence Platform",
  version: process.env.NEXT_PUBLIC_APP_VERSION || "2.0.0",
};

export const DEVELOPER_INFO = {
  name: process.env.NEXT_PUBLIC_DEVELOPER_NAME || "Prashant Kumar",
  email: process.env.NEXT_PUBLIC_DEVELOPER_EMAIL || "developer.prashant.kumar@gmail.com",
  phone: process.env.NEXT_PUBLIC_DEVELOPER_PHONE || "+91 8102985206",
  emailHref: `mailto:${process.env.NEXT_PUBLIC_DEVELOPER_EMAIL || "developer.prashant.kumar@gmail.com"}`,
  phoneHref: `tel:${(process.env.NEXT_PUBLIC_DEVELOPER_PHONE || "+91 8102985206").replace(/[^+\d]/g, "")}`,
  githubRepo:
    process.env.NEXT_PUBLIC_GITHUB_REPO ||
    "https://github.com/prashantkumardeveloper/Artificial_Intelligence_in_Retail_and_E_commerce__Transforming_Customer_Experience-",
  role: "Full-Stack AI/ML Engineer & Software Architect",
  affiliation: "Chandigarh University, Mohali, India",
  paperTitle: "Artificial Intelligence in Retail and E-commerce: Transforming Customer Experience",
  paperCitation:
    "R N Prajapati, Prashant Kumar, Aditya Prasad, Mayank Rai, Sunny Kumar, and Gaurav Kumar (2024)",
};
