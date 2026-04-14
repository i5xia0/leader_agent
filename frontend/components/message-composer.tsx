"use client";

import { FormEvent, useState } from "react";

interface MessageComposerProps {
  disabled: boolean;
  onSend: (content: string) => Promise<void>;
}

export function MessageComposer({ disabled, onSend }: MessageComposerProps) {
  const [value, setValue] = useState("");

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const trimmed = value.trim();
    if (!trimmed || disabled) {
      return;
    }

    await onSend(trimmed);
    setValue("");
  }

  return (
    <form className="composer" onSubmit={handleSubmit}>
      <textarea
        className="composer__input"
        disabled={disabled}
        onChange={(event) => setValue(event.target.value)}
        placeholder="Send a message..."
        rows={3}
        value={value}
      />
      <button className="composer__button" disabled={disabled || !value.trim()} type="submit">
        Send
      </button>
    </form>
  );
}
