/**
 * Resume schema validator.
 *
 * Exports a single function, validateResume, that accepts an unknown value
 * (typically parsed JSON) and returns a list of human-readable error strings.
 * An empty array means the document is valid.
 *
 * This module has no runtime dependencies and is intended to be bundled with
 * the browser frontend or compiled with tsc.
 */

export interface Basics {
  name: string;
  label?: string;
  email: string;
  phone?: string;
  url?: string;
  summary?: string;
  location?: { city?: string; region?: string; countryCode?: string };
  profiles?: Array<{ network: string; username: string; url: string }>;
}

export interface WorkItem {
  company: string;
  position: string;
  startDate?: string;
  endDate?: string;
  summary?: string;
  highlights?: string[];
}

export interface EducationItem {
  institution: string;
  area?: string;
  studyType?: string;
  startDate?: string;
  endDate?: string;
  score?: string;
}

export interface SkillItem {
  name: string;
  level?: string;
}

export interface Resume {
  basics: Basics;
  work?: WorkItem[];
  education?: EducationItem[];
  skills?: SkillItem[];
  languages?: Array<{ language: string; fluency: string }>;
}

type Json = unknown;

function isObject(value: Json): value is Record<string, Json> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function isNonEmptyString(value: Json): value is string {
  return typeof value === "string" && value.trim().length > 0;
}

/**
 * Validate a resume document and return a list of error messages.
 */
export function validateResume(obj: Json): string[] {
  const errors: string[] = [];

  if (!isObject(obj)) {
    errors.push("Root document must be a JSON object.");
    return errors;
  }

  const basics = obj.basics;
  if (!isObject(basics)) {
    errors.push("Field 'basics' must be an object.");
  } else {
    if (!isNonEmptyString(basics.name)) {
      errors.push("basics.name must be a non-empty string.");
    }
    if (!isNonEmptyString(basics.email)) {
      errors.push("basics.email must be a non-empty string.");
    }
    if (basics.location !== undefined && !isObject(basics.location)) {
      errors.push("basics.location must be an object when present.");
    }
    if (basics.profiles !== undefined) {
      if (!Array.isArray(basics.profiles)) {
        errors.push("basics.profiles must be an array when present.");
      } else {
        basics.profiles.forEach((profile, index) => {
          if (!isObject(profile)) {
            errors.push(`basics.profiles[${index}] must be an object.`);
            return;
          }
          if (!isNonEmptyString(profile.network)) {
            errors.push(`basics.profiles[${index}].network must be a string.`);
          }
          if (!isNonEmptyString(profile.url)) {
            errors.push(`basics.profiles[${index}].url must be a string.`);
          }
        });
      }
    }
  }

  const work = obj.work;
  if (work !== undefined) {
    if (!Array.isArray(work)) {
      errors.push("Field 'work' must be an array when present.");
    } else {
      work.forEach((item, index) => {
        if (!isObject(item)) {
          errors.push(`work[${index}] must be an object.`);
          return;
        }
        if (!isNonEmptyString(item.company)) {
          errors.push(`work[${index}].company must be a non-empty string.`);
        }
        if (!isNonEmptyString(item.position)) {
          errors.push(`work[${index}].position must be a non-empty string.`);
        }
        if (item.highlights !== undefined && !Array.isArray(item.highlights)) {
          errors.push(`work[${index}].highlights must be an array.`);
        }
      });
    }
  }

  const education = obj.education;
  if (education !== undefined) {
    if (!Array.isArray(education)) {
      errors.push("Field 'education' must be an array when present.");
    } else {
      education.forEach((item, index) => {
        if (!isObject(item)) {
          errors.push(`education[${index}] must be an object.`);
          return;
        }
        if (!isNonEmptyString(item.institution)) {
          errors.push(`education[${index}].institution must be a non-empty string.`);
        }
      });
    }
  }

  const skills = obj.skills;
  if (skills !== undefined) {
    if (!Array.isArray(skills)) {
      errors.push("Field 'skills' must be an array when present.");
    } else {
      skills.forEach((item, index) => {
        if (!isObject(item) || !isNonEmptyString(item.name)) {
          errors.push(`skills[${index}].name must be a non-empty string.`);
        }
      });
    }
  }

  return errors;
}
