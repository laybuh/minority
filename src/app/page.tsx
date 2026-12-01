import { IBM_Plex_Mono, Roboto_Mono } from "next/font/google";
import styles from "./page.module.css";

const ibmPlexMono = IBM_Plex_Mono({
  weight: "500",
  subsets: ["latin"],
});

const robotoMono = Roboto_Mono({
  weight: "400",
  subsets: ["latin"],
});

export default function Home() {
  return (
    <main className={styles.page}>
      <h1 className={`${styles.title} ${ibmPlexMono.className}`}>Lantrn</h1>
      <p className={`${styles.tagline} ${robotoMono.className}`}>
        A tool for minorities to check any city in the US.
      </p>
      <form className={`${styles.search} ${robotoMono.className}`}>
        <input
          type="search"
          name="q"
          placeholder="Search city..."
          aria-label="Search city"
          className={`${styles.input} ${robotoMono.className}`}
          required
        />
        <button type="submit" className={`${styles.submit} ${robotoMono.className}`}>
          Search
        </button>
      </form>
    </main>
  );
}
