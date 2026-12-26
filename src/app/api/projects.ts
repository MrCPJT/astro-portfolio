import { getCollection } from "astro:content";
import type { CollectionEntry } from "astro:content";
import type { Locale } from "@/app/i18n/locale";
import { UI } from "@/app/i18n/ui";

/** A project, with the language its text is in. */
export type Project = CollectionEntry<"projects"> & { locale: Locale };

/**
 * Lays a Japanese translation over its project. Fields it leaves out, such as
 * dates and tags, come from the English file.
 */
const translate = (
  project: CollectionEntry<"projects">,
  translation: CollectionEntry<"projectsJa">,
): Project => ({
  ...translation,
  collection: "projects",
  data: { ...project.data, ...translation.data },
  locale: "ja",
});

/** Every project in a locale. Those with no translation stay in English. */
export const getAllProjects = async (
  locale: Locale = "en",
): Promise<Project[]> => {
  const translations = locale === "ja" ? await getCollection("projectsJa") : [];

  const projects = (await getCollection("projects")).map((project): Project => {
    const translation = translations.find(({ id }) => id === project.id);
    return translation
      ? translate(project, translation)
      : { ...project, locale: "en" };
  });

  // Pinned projects come first, then newest start date.

  return projects.sort(
    (a, b) =>
      Number(b.data.pinned ?? false) - Number(a.data.pinned ?? false) ||
      b.data.startDate.getTime() - a.data.startDate.getTime(),
  );
};

/**
 * The year a project is filed under on the projects page: the year it
 * finished, falling back to the start year for ongoing work.
 */
export const projectYear = (project: Project): number =>
  (project.data.endDate ?? project.data.startDate).getFullYear();

export type ProjectGroup = {
  key: string;
  label: string;
  projects: Project[];
};

/**
 * Projects grouped for the projects page. Projects with no end date go
 * under "Current" first; the rest follow by year, newest first.
 */
export const getProjectGroups = async (
  locale: Locale = "en",
): Promise<ProjectGroup[]> => {
  const t = UI[locale].projects;
  const current: Project[] = [];
  const byYear = new Map<number, Project[]>();

  for (const project of await getAllProjects(locale)) {
    if (!project.data.endDate) {
      current.push(project);
      continue;
    }

    const year = projectYear(project);
    byYear.set(year, [...(byYear.get(year) ?? []), project]);
  }

  const years = [...byYear.entries()]
    .sort(([a], [b]) => b - a)
    .map(([year, projects]) => ({
      key: String(year),
      label: t.year(year),
      projects,
    }));

  return current.length > 0
    ? [{ key: "current", label: t.current, projects: current }, ...years]
    : years;
};
