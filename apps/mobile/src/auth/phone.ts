/** Turns what a mechanic types into +91XXXXXXXXXX, or null if it isn't an Indian mobile number. */
export function toIndianMobile(input: string): string | null {
  const digits = input.replace(/[\s()-]/g, '').replace(/^(\+91|0091|91(?=\d{10}$)|0)/, '');
  return /^[6-9]\d{9}$/.test(digits) ? `+91${digits}` : null;
}
