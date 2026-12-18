import "./style.css";
export const metadata = {
  title: "leadproject_ai • Sales workspace",
  description: "Qualify enquiries and arrange consultations.",
};
export default function Layout({ children }) {
  return (
    <html lang="en-IN">
      <body>{children}</body>
    </html>
  );
}
