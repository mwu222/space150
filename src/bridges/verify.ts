// @ts-nocheck — the email confirmation page: "check your inbox", "email confirmed" and "link expired".
import { resendConfirmation, setNewPassword } from "../lib/api/auth";
import { setFirstPassword } from "../lib/api/access";

export function makeVerify(Base) {
  return class VerifyBridge extends Base {
    sendLink(email) { return resendConfirmation(email); }
    async savePassword(pw) { if (this.props.reset) await setNewPassword(pw); else await setFirstPassword(pw); this.props.onGo?.(); }
    renderVals() {
      const v = super.renderVals();
      const p = this.props || {};
      v.go = () => p.onGo?.();
      v.back = () => p.onBack?.();
      if (this.state.mode === "verified" && !p.signedIn) v.goLabel = "LOG IN";
      // Same screen as an invited person's first password, worded for a reset.
      if (p.reset) { v.heading = "Choose a new password"; v.sub = (p.name ? "Hi " + p.name + ". " : "") + "Pick a new password for your account. You’ll use it the next time you log in."; }
      return v;
    }
  };
}
