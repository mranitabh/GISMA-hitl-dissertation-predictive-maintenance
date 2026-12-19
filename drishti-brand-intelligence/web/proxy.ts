import { NextResponse, type NextRequest } from "next/server";

const PUBLIC = ["/login", "/api", "/_next", "/favicon"];

// Sends signed-out visitors to /login. The API still checks every request itself;
// this only saves a round trip and a flash of empty screens.
export function proxy(req: NextRequest) {
  const { pathname } = req.nextUrl;
  if (PUBLIC.some((p) => pathname.startsWith(p))) return NextResponse.next();
  if (!req.cookies.get("drishti_session")) {
    const url = req.nextUrl.clone();
    url.pathname = "/login";
    url.search = pathname === "/" ? "" : `?next=${encodeURIComponent(pathname)}`;
    return NextResponse.redirect(url);
  }
  return NextResponse.next();
}

export const config = { matcher: ["/((?!_next/static|_next/image|favicon.ico).*)"] };
