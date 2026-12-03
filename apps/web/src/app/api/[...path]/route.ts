import { NextRequest, NextResponse } from "next/server";

const API_BASE = "http://127.0.0.1:8000";

async function getApiKey(): Promise<string> {
  return process.env.NEXT_PUBLIC_API_KEY || "";
}

async function proxyRequest(
  request: NextRequest,
  path: string[],
) {
  const targetUrl = `${API_BASE}/api/${path.join("/")}`;
  const searchParams = request.nextUrl.searchParams.toString();
  const fullUrl = searchParams ? `${targetUrl}?${searchParams}` : targetUrl;

  const apiKey = await getApiKey();
  
  const headers = new Headers(request.headers);
  headers.set("X-API-Key", apiKey);
  headers.delete("host");
  headers.delete("connection");
  headers.delete("expect");
  headers.delete("content-length");

  const isBodyMethod = request.method !== "GET" && request.method !== "HEAD";
  
  const init: RequestInit = {
    method: request.method,
    headers,
    body: isBodyMethod ? request.body : undefined,
  } as RequestInit & { duplex?: "half" };
  
  if (isBodyMethod) {
    (init as RequestInit & { duplex?: "half" }).duplex = "half";
  }

  const response = await fetch(fullUrl, init);

  const responseHeaders = new Headers(response.headers);
  responseHeaders.delete("transfer-encoding");

  return new NextResponse(response.body, {
    status: response.status,
    statusText: response.statusText,
    headers: responseHeaders,
  });
}

export async function GET(
  request: NextRequest,
  { params }: { params: Promise<{ path: string[] }> },
) {
  const { path } = await params;
  return proxyRequest(request, path);
}

export async function POST(
  request: NextRequest,
  { params }: { params: Promise<{ path: string[] }> },
) {
  const { path } = await params;
  return proxyRequest(request, path);
}

export async function PUT(
  request: NextRequest,
  { params }: { params: Promise<{ path: string[] }> },
) {
  const { path } = await params;
  return proxyRequest(request, path);
}

export async function PATCH(
  request: NextRequest,
  { params }: { params: Promise<{ path: string[] }> },
) {
  const { path } = await params;
  return proxyRequest(request, path);
}

export async function DELETE(
  request: NextRequest,
  { params }: { params: Promise<{ path: string[] }> },
) {
  const { path } = await params;
  return proxyRequest(request, path);
}

export async function OPTIONS(
  request: NextRequest,
  { params }: { params: Promise<{ path: string[] }> },
) {
  const { path } = await params;
  return proxyRequest(request, path);
}