"use client";

import { useState, useRef, useEffect, type ReactNode, isValidElement, cloneElement } from "react";
import { createPortal } from "react-dom";
import { clsx } from "clsx";

interface TooltipProps {
  content: ReactNode;
  children: React.ReactElement;
  position?: "top" | "bottom" | "left" | "right";
  delay?: number;
  offset?: number;
}

export function Tooltip({
  content,
  children,
  position = "top",
  delay = 200,
  offset = 8,
}: TooltipProps) {
  const [visible, setVisible] = useState(false);
  const timeoutRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const wrapperRef = useRef<HTMLDivElement>(null);

  const showTooltip = () => {
    if (timeoutRef.current) clearTimeout(timeoutRef.current);
    timeoutRef.current = setTimeout(() => setVisible(true), 100);
  };

  const hideTooltip = () => {
    if (timeoutRef.current) clearTimeout(timeoutRef.current);
    timeoutRef.current = setTimeout(() => setVisible(false), 100);
  };

  useEffect(() => {
    return () => {
      if (timeoutRef.current) clearTimeout(timeoutRef.current);
    };
  }, []);

  const child = children;

  const getPositionStyles = () => {
    switch (position) {
      case "top":
        return "bottom-full left-1/2 -translate-x-1/2 mb-2";
      case "bottom":
        return "top-full left-1/2 -translate-x-1/2 mt-2";
      case "right":
        return "left-full top-1/2 -translate-y-1/2 ml-2";
      case "left":
        return "right-full top-1/2 -translate-y-1/2 mr-2";
      default:
        return "bottom-full left-1/2 -translate-x-1/2 mb-2";
    }
  };

  const getTransformOrigin = () => {
    switch (position) {
      case "top":
        return "bottom center";
      case "bottom":
        return "top center";
      case "right":
        return "left center";
      case "left":
        return "right center";
      default:
        return "bottom center";
    }
  };

  const getArrowStyles = () => {
    switch (position) {
      case "top":
        return { bottom: -6, left: "50%", transform: "translateX(-50%)", borderTopColor: "#323232" };
      case "bottom":
        return { top: -6, left: "50%", transform: "translateX(-50%)", borderBottomColor: "#323232" };
      case "left":
        return { right: -6, top: "50%", transform: "translateY(-50%)", borderRightColor: "#323232" };
      case "right":
        return { left: -6, top: "50%", transform: "translateY(-50%)", borderLeftColor: "#323232" };
      default:
        return { bottom: -6, left: "50%", transform: "translateX(-50%)", borderTopColor: "#323232" };
    }
  };

  return (
    <>
      <div
        ref={wrapperRef}
        onMouseEnter={showTooltip}
        onMouseLeave={hideTooltip}
        onFocus={showTooltip}
        onBlur={hideTooltip}
      >
        {child}
      </div>
      {visible && createPortal(
        <div
          className={clsx(
            "fixed z-[700] pointer-events-none",
            getPositionStyles(),
          )}
          style={{
            transformOrigin: getTransformOrigin(),
          }}
        >
          <div
            className={clsx(
              "px-2.5 py-1.5 rounded-lg text-[11px] font-medium text-beige-100",
              "bg-darkgrey-900 border border-beige-300 shadow-lg",
              "whitespace-nowrap max-w-xs",
              "animate-slide-up",
            )}
          >
            {content}
          </div>
          <div
            className="absolute w-0 h-0 border-4 border-transparent"
            style={getArrowStyles()}
          />
        </div>
      , document.body)}
    </>
  );
}