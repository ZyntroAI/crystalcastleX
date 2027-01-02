import { ThemeProvider } from "@/contexts/ThemeContext";
import RoleGrid from "@/components/skills/RoleGrid";

export function App() {
  return (
    <ThemeProvider>
      <RoleGrid />
    </ThemeProvider>
  );
}

export default App;
